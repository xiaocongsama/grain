from __future__ import annotations

import json
import uuid
from typing import Any

from app.services import neo4j_store
from app.services.llm_service import cosine_sim, embed_text, generate_fault_summary, load_fault_embeddings


def rag_search(symptom: str, top_k: int = 5) -> dict[str, Any]:
    """RAG：向量相似度（embedding 存 Neo4j JSON）+ 文本 Cypher 召回，再由大模型综合摘要。"""
    qv = embed_text(symptom)
    text_hits = neo4j_store.search_similar_faults(symptom, top_k=top_k * 4)
    emb_rows = load_fault_embeddings()
    id_to = {e["id"]: e for e in emb_rows}

    scored: list[tuple[float, dict[str, Any]]] = []
    seen: set[str] = set()
    for r in text_hits:
        fid = r.get("id") or ""
        if fid in seen:
            continue
        seen.add(fid)
        if fid in id_to:
            s = cosine_sim(qv, id_to[fid]["vec"])
        else:
            s = 0.15
        rr = {k: v for k, v in r.items() if k != "vec"}
        scored.append((s, rr))
    for e in emb_rows:
        fid = e["id"]
        if fid in seen:
            continue
        s = cosine_sim(qv, e["vec"])
        if s > 0.35:
            scored.append(
                (
                    s,
                    {
                        "id": fid,
                        "symptom": e.get("symptom"),
                        "root_cause": e.get("root_cause"),
                        "solution": e.get("solution"),
                        "server_id": None,
                    },
                )
            )
    scored.sort(key=lambda x: x[0], reverse=True)
    best = [dict(score=float(s), **r) for s, r in scored[:top_k]]
    synthesis = generate_fault_summary(
        "用户现象：" + symptom + "\n历史相似案例：" + json.dumps(best, ensure_ascii=False)
    )
    return {"matches": best, "synthesis": synthesis}


def deposit_fault(
    server_id: str,
    symptom_text: str,
    root_cause: str,
    solution: str,
    tags: list[str] | None = None,
) -> dict[str, str]:
    """故障闭环沉淀：原因与方案写入图库并生成向量，供后续精准检索。"""
    fid = str(uuid.uuid4())
    vec = embed_text(symptom_text + "\n" + root_cause)
    neo4j_store.insert_fault_record(
        fault_id=fid,
        server_id=server_id,
        symptom_text=symptom_text,
        root_cause=root_cause,
        solution=solution,
        embedding_json=json.dumps(vec, ensure_ascii=False),
        tags=tags,
    )
    return {"fault_id": fid}
