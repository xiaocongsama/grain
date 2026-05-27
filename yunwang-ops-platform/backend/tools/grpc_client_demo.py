"""
演示客户端：模拟 5G 网关经 gRPC 持续上报告警（双向流）。
在 backend 目录执行：py -3 tools/grpc_client_demo.py
运行前请先启动 Neo4j，并另开终端：py -3 -m app.grpc_server.alert_stream_server
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

_backend_root = Path(__file__).resolve().parent.parent
if str(_backend_root) not in sys.path:
    sys.path.insert(0, str(_backend_root))

import grpc

from app.grpc_gen import alert_gateway_pb2 as pb2
from app.grpc_gen import alert_gateway_pb2_grpc as pb2_grpc


def main() -> None:
    channel = grpc.insecure_channel("127.0.0.1:50051")
    stub = pb2_grpc.AlertIngestStub(channel)

    def gen():
        for i in range(5):
            yield pb2.AlertEvent(
                device_id="srv-compute-11",
                site_id="site-east-1",
                ts_unix_ms=int(time.time() * 1000),
                severity="WARN" if i % 2 == 0 else "CRIT",
                metric_name="cpu_usage",
                metric_value=78.0 + i,
                labels={"slice": "5gc", "nf": "amf"},
            )
            time.sleep(0.3)

    for ack in stub.StreamAlerts(gen()):
        print("ack", ack.accepted, ack.detail)


if __name__ == "__main__":
    main()
