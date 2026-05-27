from __future__ import annotations

import json
from typing import Any

from neo4j import GraphDatabase

from app.config import settings


def _driver():
    return GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
    )


# Neo4j 5.x：execute_query / 单次运行仅支持一条语句，故拆成多条依次执行。
SCHEMA_STATEMENTS: tuple[str, ...] = (
    "CREATE CONSTRAINT server_id IF NOT EXISTS FOR (s:Server) REQUIRE s.id IS UNIQUE",
    "CREATE CONSTRAINT fault_id IF NOT EXISTS FOR (f:FaultRecord) REQUIRE f.id IS UNIQUE",
    "CREATE INDEX fault_symptom IF NOT EXISTS FOR (f:FaultRecord) ON (f.symptom_text)",
)


def ensure_schema() -> None:
    with _driver() as drv:
        for stmt in SCHEMA_STATEMENTS:
            drv.execute_query(stmt)


def upsert_server(server_id: str, name: str, rack: str, **props: Any) -> None:
    q = """
    MERGE (s:Server {id: $id})
    SET s.name = $name, s.rack = $rack, s += $props
    """
    with _driver() as drv:
        drv.execute_query(q, id=server_id, name=name, rack=rack, props=props)


def insert_fault_record(
    fault_id: str,
    server_id: str,
    symptom_text: str,
    root_cause: str,
    solution: str,
    embedding_json: str | None,
    tags: list[str] | None = None,
) -> None:
    tags = tags or []
    q = """
    MERGE (s:Server {id: $sid})
    MERGE (f:FaultRecord {id: $fid})
    SET f.symptom_text = $symptom,
        f.root_cause = $cause,
        f.solution = $solution,
        f.embedding_json = $emb,
        f.tags = $tags
    MERGE (f)-[:OCCURRED_ON]->(s)
    """
    with _driver() as drv:
        drv.execute_query(
            q,
            sid=server_id,
            fid=fault_id,
            symptom=symptom_text,
            cause=root_cause,
            solution=solution,
            emb=embedding_json or "",
            tags=tags,
        )


def insert_alert_event(
    device_id: str,
    site_id: str,
    severity: str,
    metric_name: str,
    metric_value: float,
    labels: dict[str, str],
    ts_unix_ms: int,
) -> str:
    """写入实时告警节点并关联 Server（若 device_id 与 Server.id 对齐）。"""
    import uuid

    aid = str(uuid.uuid4())
    labels_json = json.dumps(labels, ensure_ascii=False)
    q = """
    MERGE (s:Server {id: $device_id})
    ON CREATE SET s.name = $device_id, s.rack = 'unknown'
    CREATE (a:Alert {id: $aid, site_id: $site_id, severity: $severity,
      metric_name: $metric_name, metric_value: $metric_value,
      labels_json: $labels_json, ts_unix_ms: $ts})
    CREATE (a)-[:TARGETS]->(s)
    RETURN a.id AS id
    """
    with _driver() as drv:
        rows = drv.execute_query(
            q,
            device_id=device_id,
            site_id=site_id,
            severity=severity,
            metric_name=metric_name,
            metric_value=metric_value,
            labels_json=labels_json,
            ts=ts_unix_ms,
            aid=aid,
        )
    return rows.records[0]["id"] if rows.records else aid


def search_similar_faults(symptom_text: str, top_k: int = 5) -> list[dict[str, Any]]:
    """简单文本检索；若存在 embedding_json 可在应用层做向量相似度（见 rag_service）。"""
    q = """
    MATCH (f:FaultRecord)
    WHERE toLower(f.symptom_text) CONTAINS toLower($needle)
       OR toLower(f.root_cause) CONTAINS toLower($needle)
       OR ANY(t IN coalesce(f.tags, []) WHERE toLower(t) CONTAINS toLower($needle))
    OPTIONAL MATCH (f)-[:OCCURRED_ON]->(s:Server)
    RETURN f.id AS id,
           f.symptom_text AS symptom,
           f.root_cause AS root_cause,
           f.solution AS solution,
           s.id AS server_id
    LIMIT $k
    """
    needle = symptom_text[:200]
    with _driver() as drv:
        res = drv.execute_query(q, needle=needle, k=top_k)
    return [r.data() for r in res.records]


def list_servers() -> list[dict[str, Any]]:
    q = "MATCH (s:Server) RETURN s.id AS id, s.name AS name, s.rack AS rack"
    with _driver() as drv:
        res = drv.execute_query(q)
    return [r.data() for r in res.records]


def fault_records_with_embeddings() -> list[dict[str, Any]]:
    q = """
    MATCH (f:FaultRecord)
    WHERE coalesce(f.embedding_json, '') <> ''
    RETURN f.id AS id, f.symptom_text AS symptom, f.root_cause AS root_cause,
           f.solution AS solution, f.embedding_json AS emb
    """
    with _driver() as drv:
        res = drv.execute_query(q)
    out: list[dict[str, Any]] = []
    for r in res.records:
        d = r.data()
        try:
            d["vec"] = json.loads(d.pop("emb"))
        except Exception:
            continue
        out.append(d)
    return out


def recent_alerts(limit: int = 20) -> list[dict[str, Any]]:
    q = """
    MATCH (a:Alert)-[:TARGETS]->(s:Server)
    RETURN a.id AS id, a.severity AS severity, a.metric_name AS metric_name,
           a.metric_value AS metric_value, a.ts_unix_ms AS ts, s.id AS server_id
    ORDER BY a.ts_unix_ms DESC
    LIMIT $limit
    """
    with _driver() as drv:
        res = drv.execute_query(q, limit=limit)
    return [r.data() for r in res.records]
