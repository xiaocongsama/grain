import { useState } from "react";
import type { ServerRow } from "../api";
import { depositKnowledge, searchRag } from "../api";

type Props = { server: ServerRow | null; onClear: () => void };

export function KnowledgePanel({ server, onClear }: Props) {
  const [q, setQ] = useState("");
  const [synthesis, setSynthesis] = useState("");
  const [matches, setMatches] = useState<unknown[]>([]);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [root, setRoot] = useState("");
  const [fix, setFix] = useState("");

  const runSearch = async () => {
    setBusy(true);
    setErr(null);
    try {
      const j = await searchRag(q || (server ? `节点 ${server.id} 异常` : "CPU 持续偏高"));
      setSynthesis(j.synthesis);
      setMatches(j.matches);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const runDeposit = async () => {
    if (!server) return;
    setBusy(true);
    setErr(null);
    try {
      await depositKnowledge({
        server_id: server.id,
        symptom_text: q || `节点 ${server.id} 异常`,
        root_cause: root,
        solution: fix,
        tags: ["赛场演示", server.rack],
      });
      setRoot("");
      setFix("");
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <aside
      style={{
        borderLeft: "1px solid #2a4066",
        padding: 16,
        overflow: "auto",
        background: "linear-gradient(180deg, #0a1224 0%, #070d18 100%)",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2 style={{ margin: 0, fontSize: 18 }}>知识检索与闭环沉淀</h2>
        <button type="button" onClick={onClear} style={{ opacity: 0.85 }}>
          清除选中
        </button>
      </div>
      <p style={{ fontSize: 13, opacity: 0.85, lineHeight: 1.5 }}>
        右侧对接 FastAPI：RAG（百炼/Ollama）+ Neo4j 图库。每次故障处置后可将根因与方案入库，后续相似告警秒级命中历史案例。
      </p>
      {server && (
        <div style={{ marginBottom: 12, padding: 10, background: "#121c34", borderRadius: 8 }}>
          <div style={{ fontWeight: 600 }}>当前选中节点</div>
          <div style={{ fontSize: 13 }}>
            {server.name} · {server.id} · {server.rack}
          </div>
        </div>
      )}
      <label style={{ fontSize: 13 }}>现象 / 检索句</label>
      <textarea
        value={q}
        onChange={(e) => setQ(e.target.value)}
        rows={3}
        style={{ width: "100%", marginTop: 6, marginBottom: 10, background: "#0e1628", color: "#e8f0ff" }}
      />
      <button type="button" disabled={busy} onClick={runSearch} style={{ marginBottom: 14 }}>
        相似案例检索（RAG + 图）
      </button>
      {err && (
        <div
          style={{
            marginBottom: 12,
            padding: 10,
            borderRadius: 8,
            background: "rgba(180,40,40,0.2)",
            border: "1px solid #b03030",
            color: "#ffb4b4",
            fontSize: 13,
            whiteSpace: "pre-wrap",
          }}
        >
          {err}
        </div>
      )}
      <div style={{ fontSize: 13, whiteSpace: "pre-wrap", opacity: 0.95, marginBottom: 12 }}>
        {synthesis || "检索结果将显示模型综合结论…"}
      </div>
      <details style={{ marginBottom: 14 }}>
        <summary style={{ cursor: "pointer" }}>命中列表（JSON）</summary>
        <pre style={{ fontSize: 11, overflow: "auto", maxHeight: 160 }}>
          {JSON.stringify(matches, null, 2)}
        </pre>
      </details>
      <h3 style={{ fontSize: 15 }}>故障闭环入库</h3>
      <label style={{ fontSize: 13 }}>根因</label>
      <textarea value={root} onChange={(e) => setRoot(e.target.value)} rows={2} style={{ width: "100%", background: "#0e1628", color: "#e8f0ff" }} />
      <label style={{ fontSize: 13 }}>解决方案</label>
      <textarea value={fix} onChange={(e) => setFix(e.target.value)} rows={3} style={{ width: "100%", background: "#0e1628", color: "#e8f0ff" }} />
      <button type="button" disabled={busy || !server} onClick={runDeposit} style={{ marginTop: 8 }}>
        写入 Neo4j 知识图谱
      </button>
    </aside>
  );
}
