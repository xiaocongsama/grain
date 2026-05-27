export type ServerRow = { id: string; name: string; rack: string };

export type CommandEvalOk = {
  allowed: true;
  simulated: boolean;
  risk_score: number;
  category: string;
  reason: string;
  simulated_stdout: string;
  target_server_id: string;
  command: string;
};

function errorMessageFromBody(raw: string): string {
  try {
    const j = JSON.parse(raw) as { detail?: unknown };
    if (typeof j.detail === "string") return j.detail;
    if (Array.isArray(j.detail)) return JSON.stringify(j.detail);
  } catch {
    /* use raw */
  }
  return raw;
}

async function readApiError(r: Response): Promise<string> {
  return errorMessageFromBody(await r.text());
}

export async function evalCommand(targetServerId: string, command: string) {
  const r = await fetch("/api/security/command-eval", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ target_server_id: targetServerId, command }),
  });
  const raw = await r.text();
  if (!r.ok) throw new Error(errorMessageFromBody(raw));
  return JSON.parse(raw) as CommandEvalOk;
}

export async function searchRag(symptom: string) {
  const r = await fetch("/api/rag/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symptom, top_k: 5 }),
  });
  if (!r.ok) throw new Error(await readApiError(r));
  return r.json() as Promise<{ matches: unknown[]; synthesis: string }>;
}

export async function depositKnowledge(body: {
  server_id: string;
  symptom_text: string;
  root_cause: string;
  solution: string;
  tags?: string[];
}) {
  const r = await fetch("/api/knowledge/deposit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await readApiError(r));
  return r.json() as Promise<{ fault_id: string }>;
}
