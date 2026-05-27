from __future__ import annotations

import asyncio
import json
import logging
import threading
from datetime import datetime
from typing import Callable

import paho.mqtt.client as mqtt
from sqlalchemy import select

from app.core.config import settings
from app.db.session import async_session
from app.db.models import EnvData, GasData, MqttTelemetry, Sensor

logger = logging.getLogger(__name__)


def _driver_bin_map() -> dict:
    try:
        return json.loads(settings.MQTT_DRIVER_BIN_MAP or "{}")
    except json.JSONDecodeError:
        logger.warning("Invalid MQTT_DRIVER_BIN_MAP JSON, ignoring map")
        return {}


async def _apply_derived_timeseries(driver_id: str, payload: dict) -> None:
    m = _driver_bin_map()
    raw_bin = m.get(driver_id)
    if raw_bin is None:
        logger.info(
            "MQTT driver_id=%s 不在 MQTT_DRIVER_BIN_MAP 映射中，跳过派生时序写入。当前映射: %s",
            driver_id, m
        )
        return
    try:
        bin_id = int(raw_bin)
    except (TypeError, ValueError):
        return

    async with async_session() as session:
        th_list = payload.get("temp_humidity")
        if isinstance(th_list, list) and th_list:
            first = th_list[0]
            if isinstance(first, dict):
                temp = first.get("temp")
                humi = first.get("humidity")
                if temp is not None or humi is not None:
                    r = await session.execute(
                        select(Sensor.id).where(
                            Sensor.bin_id == bin_id,
                            Sensor.type == "temp_humi",
                        ).limit(1)
                    )
                    sid = r.scalar_one_or_none()
                    if sid is not None:
                        session.add(
                            EnvData(
                                bin_id=bin_id,
                                sensor_id=sid,
                                temperature=temp,
                                humidity=humi,
                                timestamp=datetime.utcnow(),
                            )
                        )

        co2_list = payload.get("co2")
        ph3_list = payload.get("ph3")
        co2_f = None
        ph3_f = None
        if isinstance(co2_list, list) and co2_list and isinstance(
            co2_list[0], (int, float)
        ):
            co2_f = float(co2_list[0])
        if isinstance(ph3_list, list) and ph3_list and isinstance(
            ph3_list[0], (int, float)
        ):
            ph3_f = float(ph3_list[0])

        if co2_f is not None or ph3_f is not None:
            r = await session.execute(
                select(Sensor.id).where(
                    Sensor.bin_id == bin_id,
                    Sensor.type == "gas",
                ).limit(1)
            )
            sid = r.scalar_one_or_none()
            if sid is not None:
                session.add(
                    GasData(
                        bin_id=bin_id,
                        sensor_id=sid,
                        co2_ppm=co2_f,
                        ph3_ppm=ph3_f,
                        timestamp=datetime.utcnow(),
                    )
                )

        await session.commit()


async def process_mqtt_message(topic: str, raw: bytes) -> None:
    try:
        text = raw.decode("utf-8")
        data = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        logger.warning("MQTT payload decode/json error: %s", e)
        return

    if not isinstance(data, dict):
        logger.warning("MQTT JSON root must be an object")
        return

    driver_id = data.get("driver_id")
    if not driver_id or not isinstance(driver_id, str):
        logger.warning("MQTT payload missing driver_id string")
        return

    logger.info("MQTT 收到消息: driver_id=%s topic=%s", driver_id, topic)

    net = data.get("network_type")
    if net is not None and not isinstance(net, str):
        net = str(net)

    async with async_session() as session:
        session.add(
            MqttTelemetry(
                driver_id=driver_id,
                network_type=net,
                topic=topic,
                payload=data,
            )
        )
        await session.commit()

    try:
        await _apply_derived_timeseries(driver_id, data)
    except Exception:
        logger.exception(
            "Derived timeseries from MQTT failed for driver_id=%s", driver_id
        )


def start_mqtt_ingest(app_loop: asyncio.AbstractEventLoop) -> Callable[[], None]:
    """在独立线程中跑 Paho MQTT，避免 Windows 上 Uvicorn 使用 ProactorEventLoop 时与异步 MQTT 冲突。"""
    import random
    import string
    
    # 增加随机后缀防止 Client ID 冲突导致互踢
    random_id = ''.join(random.choices(string.ascii_letters + string.digits, k=4))
    client_id = f"{settings.MQTT_CLIENT_ID}-{random_id}"
    
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
        client_id=client_id,
        protocol=mqtt.MQTTv311,
    )
    
    if settings.MQTT_USERNAME is not None:
        client.username_pw_set(
            settings.MQTT_USERNAME,
            settings.MQTT_PASSWORD or "",
        )

    def on_connect(
        client: mqtt.Client,
        userdata: object,
        flags: object,
        rc: int,
    ) -> None:
        if rc == 0:
            client.subscribe(settings.MQTT_TOPIC)
            if settings.LOG_MQTT:
                print("\n" + "=" * 50)
                print("MQTT 消息引擎连接成功")
                print(f"订阅主题: {settings.MQTT_TOPIC}")
                print(f"服务地址: {settings.MQTT_HOST}:{settings.MQTT_PORT}")
                print(f"客户端ID: {client_id}")
                print("=" * 50 + "\n")
            logger.info("MQTT connected and subscribed to %s", settings.MQTT_TOPIC)
        else:
            if settings.LOG_MQTT:
                print(f"MQTT 连接失败, 错误码: {rc}")
            logger.warning("MQTT connect failed with rc=%s", rc)

    def on_disconnect(client, userdata, rc):
        if rc != 0:
            if settings.LOG_MQTT:
                print(f"MQTT 连接断开 (rc={rc}), 正在尝试自动重连...")
            logger.warning("MQTT disconnected unexpectedly, rc=%s", rc)

    def on_message(client: mqtt.Client, userdata: object, msg: mqtt.MQTTMessage) -> None:
        try:
            pl = msg.payload
            if not isinstance(pl, (bytes, bytearray)):
                pl = bytes(pl)
            
            # 实时打印收到的数据包
            if settings.LOG_MQTT:
                print(f"\n[接收到 MQ 消息] 主题: {msg.topic}")
                print(f"载荷数据: {pl.decode('utf-8', errors='ignore')}")
            
            asyncio.run_coroutine_threadsafe(
                process_mqtt_message(str(msg.topic), pl),
                app_loop,
            )
        except Exception:
            logger.exception("Failed to process MQTT message")

    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    
    try:
        client.connect(settings.MQTT_HOST, settings.MQTT_PORT, keepalive=60)
        client.loop_start()
    except Exception as e:
        if settings.LOG_MQTT:
            print(f"MQTT 初始连接失败: {e}")
        logger.error("MQTT initial connection failed: %s", e)

    def shutdown() -> None:
        if settings.LOG_MQTT:
            print("正在停止 MQTT 引擎...")
        client.loop_stop()
        client.disconnect()
        if settings.LOG_MQTT:
            print("MQTT 引擎已停止")

    return shutdown
