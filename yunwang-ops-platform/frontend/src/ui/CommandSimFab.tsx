import { useState } from "react";
import { evalCommand } from "../api";

type Props = { selectedServerId: string | null };

export function CommandSimFab({ selectedServerId }: Props) {
  const [open, setOpen] = useState(false);
  const [command, setCommand] = useState("ls -la");
  const [targetId, setTargetId] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [okBlock, setOkBlock] = useState<{
    risk_score: number;
    category: string;
    reason: string;
    simulated_stdout: string;
  } | null>(null);

  const effectiveId = (targetId || selectedServerId || "").trim();

  const onSubmit = async () => {
    setError(null);
    setOkBlock(null);
    if (!effectiveId) {
      setError("请先在大屏选中节点，或手动填写目标 server id。");
      return;
    }
    setBusy(true);
    try {
      const j = await evalCommand(effectiveId, command);
      setOkBlock({
        risk_score: j.risk_score,
        category: j.category,
        reason: j.reason,
        simulated_stdout: j.simulated_stdout,
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <button
        type="button"
        title="模拟运维命令（安全评估）"
        onClick={() => setOpen((v) => !v)}
        style={{
          position: "fixed",
          right: 0,
          top: "50%",
          transform: "translateY(-50%)",
          zIndex: 40,
          writingMode: "vertical-rl",
          textOrientation: "mixed",
          padding: "14px 8px",
          borderRadius: "8px 0 0 8px",
          border: "1px solid #2a4a7a",
          borderRight: "none",
          background: "rgba(10,18,40,0.92)",
          color: "#e8f0ff",
          cursor: "pointer",
          fontSize: 14,
          letterSpacing: 4,
          boxShadow: "-2px 0 12px rgba(0,0,0,0.35)",
        }}
      >
        运维模拟
      </button>
      {open && (
        <div
          role="dialog"
          aria-label="模拟命令评估"
          style={{
            position: "fixed",
            right: 0,
            top: "50%",
            transform: "translateY(-50%)",
            zIndex: 39,
            width: 360,
            marginRight: 46,
            padding: 14,
            borderRadius: 10,
            border: "1px solid #2a4a7a",
            background: "linear-gradient(180deg, #0c1628 0%, #070d18 100%)",
            color: "#e8f0ff",
            boxShadow: "0 12px 40px rgba(0,0,0,0.45)",
          }}
        >
          <div style={{ fontWeight: 700, marginBottom: 8 }}>Linux 命令（后端评估）</div>
          <p style={{ fontSize: 12, opacity: 0.85, margin: "0 0 10px", lineHeight: 1.45 }}>
            《安全风险评估》基于命令等级例如 ls（只读，低风险）、rm -rf /*（高危），进行可视化安全评估。
          </p>
          <label style={{ fontSize: 12 }}>目标 server_id</label>
          <input
            value={targetId || selectedServerId || ""}
            onChange={(e) => setTargetId(e.target.value)}
            placeholder="选中机架后自动带入"
            style={{
              width: "100%",
              marginTop: 4,
              marginBottom: 10,
              padding: 8,
              background: "#0e1628",
              color: "#e8f0ff",
              border: "1px solid #2a4066",
              borderRadius: 6,
            }}
          />
          <label style={{ fontSize: 12 }}>命令</label>
          <textarea
            value={command}
            onChange={(e) => setCommand(e.target.value)}
            rows={3}
            style={{
              width: "100%",
              marginTop: 4,
              marginBottom: 10,
              background: "#0e1628",
              color: "#e8f0ff",
              border: "1px solid #2a4066",
              borderRadius: 6,
            }}
          />
          <button type="button" disabled={busy} onClick={onSubmit} style={{ marginRight: 8 }}>
            {busy ? "评估中…" : "提交评估"}
          </button>
          <button type="button" disabled={busy} onClick={() => setOpen(false)}>
            关闭
          </button>
          {error && (
            <div
              style={{
                marginTop: 12,
                padding: 10,
                borderRadius: 8,
                background: "rgba(180,40,40,0.2)",
                border: "1px solid #b03030",
                color: "#ffb4b4",
                fontSize: 13,
                whiteSpace: "pre-wrap",
              }}
            >
              {error}
            </div>
          )}
          {okBlock && (
            <div
              style={{
                marginTop: 12,
                padding: 10,
                borderRadius: 8,
                background: "#121c34",
                border: "1px solid #2a4a7a",
                fontSize: 13,
              }}
            >
              <div style={{ marginBottom: 6 }}>
                <span style={{ opacity: 0.85 }}>风险分：</span>
                <strong>{okBlock.risk_score}</strong>
                <span style={{ opacity: 0.85, marginLeft: 10 }}>类别：</span>
                {okBlock.category}
              </div>
              <div style={{ marginBottom: 8, opacity: 0.95 }}>{okBlock.reason}</div>
              <div style={{ fontSize: 12, opacity: 0.8, marginBottom: 4 }}>模拟终端输出</div>
              <pre
                style={{
                  margin: 0,
                  padding: 8,
                  background: "#0a1220",
                  borderRadius: 6,
                  fontSize: 12,
                  overflow: "auto",
                  maxHeight: 160,
                  whiteSpace: "pre-wrap",
                }}
              >
                {okBlock.simulated_stdout || "（模型未返回模拟输出）"}
              </pre>
            </div>
          )}
        </div>
      )}
    </>
  );
}
