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
    stop = threading.Event()
    holder: dict[str, mqtt.Client | None] = {"client": None}

    def on_connect(
        client: mqtt.Client,
        userdata: object,
        flags: object,
        rc: int,
    ) -> None:
        if rc == 0:
            client.subscribe(settings.MQTT_TOPIC)
            logger.info(
                "MQTT subscribed topic=%s host=%s:%s",
                settings.MQTT_TOPIC,
                settings.MQTT_HOST,
                settings.MQTT_PORT,
            )
        else:
            logger.warning("MQTT connect failed with rc=%s", rc)

    def on_message(client: mqtt.Client, userdata: object, msg: mqtt.MQTTMessage) -> None:
        try:
            pl = msg.payload
            if not isinstance(pl, (bytes, bytearray)):
                pl = bytes(pl)
            asyncio.run_coroutine_threadsafe(
                process_mqtt_message(str(msg.topic), pl),
                app_loop,
            )
        except RuntimeError:
            pass
        except Exception:
            logger.exception("Failed to schedule MQTT message handler")

    def worker() -> None:
        backoff = 3.0
        while not stop.is_set():
            c: mqtt.Client | None = None
            try:
                c = mqtt.Client(
                    callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
                    client_id=settings.MQTT_CLIENT_ID,
                    protocol=mqtt.MQTTv311,
                )
                if settings.MQTT_USERNAME is not None:
                    c.username_pw_set(
                        settings.MQTT_USERNAME,
                        settings.MQTT_PASSWORD or "",
                    )
                c.on_connect = on_connect
                c.on_message = on_message
                c.connect(settings.MQTT_HOST, settings.MQTT_PORT, keepalive=60)
                holder["client"] = c
                backoff = 3.0
                c.loop_forever()
            except Exception:
                logger.exception(
                    "MQTT client error, reconnect in %.1fs", backoff
                )
            finally:
                holder["client"] = None
                try:
                    if c is not None:
                        c.loop_stop()
                except Exception:
                    pass
                try:
                    if c is not None:
                        c.disconnect()
                except Exception:
                    pass

            if stop.wait(timeout=backoff):
                break
            backoff = min(backoff * 1.5, 60.0)

    th = threading.Thread(
        target=worker, name="mqtt-ingest", daemon=True
    )
    th.start()

    def shutdown() -> None:
        stop.set()
        c = holder.get("client")
        if c is not None:
            try:
                c.disconnect()
            except Exception:
                pass
        th.join(timeout=10.0)

    return shutdown
