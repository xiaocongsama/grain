from __future__ import annotations

import logging
import time
from concurrent import futures

import grpc

from neo4j.exceptions import AuthError, ServiceUnavailable

from app.config import settings
from app.services import neo4j_store

_pb2_grpc_err: BaseException | None = None
try:
    from app.grpc_gen import alert_gateway_pb2 as pb2
    from app.grpc_gen import alert_gateway_pb2_grpc as pb2_grpc
except ImportError as e:
    pb2 = None  # type: ignore[assignment]
    pb2_grpc = None  # type: ignore[assignment]
    _pb2_grpc_err = e
except Exception as e:  # noqa: BLE001 — 生成桩里 grpc 版本检查可能抛 RuntimeError
    pb2 = None  # type: ignore[assignment]
    pb2_grpc = None  # type: ignore[assignment]
    _pb2_grpc_err = e
else:
    _pb2_grpc_err = None

log = logging.getLogger("grpc_alert")


if pb2_grpc and pb2:

    class AlertIngestServicer(pb2_grpc.AlertIngestServicer):
        def StreamAlerts(self, request_iterator, context):  # noqa: N802
            for evt in request_iterator:
                neo4j_store.insert_alert_event(
                    device_id=evt.device_id,
                    site_id=evt.site_id,
                    severity=evt.severity,
                    metric_name=evt.metric_name,
                    metric_value=evt.metric_value,
                    labels=dict(evt.labels),
                    ts_unix_ms=evt.ts_unix_ms or int(time.time() * 1000),
                )
                yield pb2.Ack(accepted=True, detail="ingested")

else:
    AlertIngestServicer = None  # type: ignore[misc, assignment]


def serve() -> None:
    if pb2_grpc is None or AlertIngestServicer is None:
        hint = (
            "1) 在 backend 目录执行 protoc 生成桩代码；\n"
            "2) 将 app/grpc_gen/alert_gateway_pb2_grpc.py 顶部的 "
            "`import alert_gateway_pb2` 改为 `from . import alert_gateway_pb2`（每次 protoc 后可能被覆盖）。\n"
            "原错误："
        )
        raise SystemExit(f"{hint}\n{_pb2_grpc_err!r}")
    try:
        neo4j_store.ensure_schema()
    except AuthError as e:
        raise SystemExit(
            "Neo4j 认证失败（用户名或密码不对）。\n"
            "请在本项目根目录或 backend 目录的 .env 中设置：\n"
            "  NEO4J_URI=bolt://localhost:7687\n"
            "  NEO4J_USER=neo4j\n"
            "  NEO4J_PASSWORD=<与数据库一致的密码>\n"
            "若使用本仓库 docker-compose，默认识别为用户 neo4j / 密码 changeme；\n"
            "若你首次启动 Neo4j 时改过密码，或 Neo4j Desktop 用了另一套口令，请把 NEO4J_PASSWORD 改成当前真实密码。\n"
            f"驱动原始错误: {e}"
        ) from e
    except ServiceUnavailable as e:
        raise SystemExit(
            "无法连接 Neo4j（地址或端口不通）。\n"
            "请确认 Neo4j 已启动，且 NEO4J_URI 正确（例如 bolt://localhost:7687）。\n"
            f"驱动原始错误: {e}"
        ) from e
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    pb2_grpc.add_AlertIngestServicer_to_server(AlertIngestServicer(), server)
    server.add_insecure_port(settings.grpc_alert_listen)
    server.start()
    log.info("gRPC AlertIngest 监听 %s", settings.grpc_alert_listen)
    server.wait_for_termination()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    serve()
