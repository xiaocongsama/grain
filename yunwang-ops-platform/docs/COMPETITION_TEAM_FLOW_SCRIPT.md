# 云网运维平台 · 四人技能展示逐字稿（边写代码边讲解）

> 本文按**现场演示**顺序组织：每人先作职责与动机说明，再声明技能点，随后**书写稿内给出的核心代码**。完整文件以仓库为准，可对照 [COMPETITION_LIVE_DEMO.md](COMPETITION_LIVE_DEMO.md)。

---

现在我们开始进入技能展示环节。

---

## 第一部分：前端开发工程师 —— 三维大屏（核心联动片段）

**【前端开发工程师】**  
作为前端工程师，我在本项目中主要负责**运维数字孪生大屏**的开发与视觉设计。针对**故障点难对齐、二维表格数据与现场难以匹配导致运维工程师难以快速找到故障设备**的痛点，我将使用 **数字孪生技术 渲染3D机柜**把并把故障点位置以及故障数据 映射到数字大屏，并用**可移动智能体**标出当前分析对象。

下面我**将**以 **机柜坐标推导**渲染作为实操展示

```tsx
// 边写边说：为了便于后期维护，我们将机房数据抽象为二维坐标，便于后期机房的扩展和变更
const RACK_LAYOUT: Record<string, [number, number]> = { "RACK-A1": [-4, -2], "RACK-B2": [2, 1], "RACK-C1": [6, -1] };

// 下面我们来做渲染函数
const serverMeshes = useMemo(
  () =>
    servers.map((s, i) => {

      // 边写边说：用 in 判断 rack 是否合法；防止错误的编号导致场景坐标计算异常
      const rack = s.rack in RACK_LAYOUT ? s.rack : "RACK-B2";
      // 取出机柜的二维点
      const [bx, bz] = RACK_LAYOUT[rack];
      const slot = (i % 4) * 0.9;
      // 防止多个机柜并排导致视觉观感较差，我们加一点差值
      return { s, pos: [bx + slot * 0.2, 1.2, bz + slot] as [number, number, number] };
    }),
  [servers]
);

// 现在我们要完成让智能体逐帧走向机柜的动画
useFrame((_, d) => {
    // 这里我们选择合适的步长
  if (agentRef.current) agentRef.current.position.lerp(agentTarget, Math.min(1, d * 2.2));
});

// 下面我们要对聚焦点进行设置
useEffect(() => {
    // 如果鼠标没有点击其他的机柜，那么我们就不进行渲染和计算，避免性能的过渡浪费
  if (!focus) return;
  // 筛选出用户点击的机柜与我们存储的此机柜的数据
  const m = serverMeshes.find((x) => x.s.id === focus.id);
  // 下面要使用 3d 引擎渲染，让模型与3d视图关联起来并设置合适的模板高度
  if (m) setAgentTarget(new THREE.Vector3(m.pos[0] + 1.1, 0.55, m.pos[2] + 0.8));
}, [focus, serverMeshes]);
```

侧栏「运维模拟」走的是 **AI 安全工程师**在后端开放的 `POST /api/security/command-eval`；**呼叫逻辑由前端来写**，与安全岗位分工：**安全负责路由与判别，前端负责 fetch 与用户提示**。下面是一段与仓库对齐的封装（口述与 `# 边写边说` 同步）。

```ts
export async function evalCommand(targetServerId: string, command: string) {
  // 边写边说：把用户选中的目标机和拟执行命令发到安全评估接口（路径与安全同学注册的 FastAPI 一致）。
  const r = await fetch("/api/security/command-eval", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ target_server_id: targetServerId, command }),
  });
  // 边写边说：先按文本接住响应，.errors 或非 JSON 都能在下一步统一报错。
  const raw = await r.text();
  // 边写边说：403/400 时把服务端 detail 转成界面可读错误（errorMessageFromBody 在仓库工具函数里）。
  if (!r.ok) throw new Error(errorMessageFromBody(raw));
  // 边写边说：只有通过校验时才解析 JSON，打上类型方便侧栏渲染「允许 + 模拟输出」。
  return JSON.parse(raw) as CommandEvalOk;
}
```

> **说明**：`serverMeshes` 须被下方 `map` 渲染机柜柱、`onRackClick` 里也可 `find` 后 `setAgentTarget`（与 `focus` 分支同一套偏移，见仓库）。默写结束后保存，回到大屏点击机柜，应看到**红点平滑走向**选中设备。侧栏与安全接口的联调可在此段之后补充演示。

**【前端开发工程师 · 小结】**  
本段核心代码编写完成。打开大屏：点击已有场景中的机柜，智能体应**连续平滑**靠近该机位而非瞬移；

**【前端开发工程师 · 交接】**  
三维联动关键路径演示完毕。接下来请**后端开发工程师**进行 API 聚合与拓扑数据落库侧的代码演示。

---

## 第二部分：后端开发工程师 —— API 聚合与拓扑下发

空

**【后端开发工程师 · 交接】**  
拓扑与聚合层就绪。接下来请**大模型应用开发工程师**演示告警流式入库与 RAG 检索管线。

---

## 第三部分：大模型应用开发工程师 —— 流式告警与 RAG

**【大模型应用开发工程师】**  
作为大模型应用开发工程师，我负责把**实时告警进入图库**与**运维知识检索**串成可运行管线：网关侧用 gRPC **长连接**持续上送结构化事件，服务端 使用 Neo4j 完成文本数据的向量化存储；检索侧结合 **百炼 embedding** 向量切割模型、 **Cypher 文本召回** 和向量相似度排序，最后由大模型生成**短摘要**，避免「只堆模型、没有数据闭环」。

下面我以**流式告警处理**与 `**rag_search` 主路径**为技能点进行演示

```python
# 边写边说：我们首先要进行基于grpc的流式输出方法的编写
def StreamAlerts(self, request_iterator, context):
    # 边写边说：循环客户端持续推过来的告警序列。
    for evt in request_iterator:
        # 边写边说：每来一条就写入 Neo4j，图里能跟设备节点关联起来。
        neo4j_store.insert_alert_event(
            # 设备id
            device_id=evt.device_id,
            # 机房
            site_id=evt.site_id,
            # 故障级别
            severity=evt.severity,
            # 指标
            metric_name=evt.metric_name,
            # 异常数值
            metric_value=evt.metric_value,
            # 附加标签
            labels=dict(evt.labels),
            # 数据时间戳
            ts_unix_ms=evt.ts_unix_ms or int(time.time() * 1000),
        )
        # 边写边说：落库后立刻 Ack，通知客户端，再发下一条，数据流才不堵。
        yield pb2.Ack(accepted=True, detail="ingested")


# 边写边说：下面我们要完成rag的检索增强，实际上就是先找相似工单/故障，再让大模型压成一段话。
def rag_search(symptom: str, top_k: int = 5) -> dict[str, Any]:
    # 边写边说：把症状压成向量，后面和库里向量比「像不像」。
    qv = embed_text(symptom)
    # 边写边说：经过我们的大量测试，我们选择，多筛选出一些数据为后面的重排序做准备
    text_hits = neo4j_store.search_similar_faults(symptom, top_k=top_k * 4)
    # 边写边说：读出已存的 embedding 表，用来做向量精排。
    emb_rows = load_fault_embeddings()
    # 边写边说：将案例ID和记录绑定起来，为后面进行数据的分析准备
    id_to = {e["id"]: e for e in emb_rows}

    # 边写边说：scored 里放 (得分, 案例)；seen 避免同一条重复进榜。
    scored: list[tuple[float, dict[str, Any]]] = []
    seen: set[str] = set()
    # 边写边说：第一轮只处理「文本召回」命中的条目。
    for r in text_hits:
        # 边写边说：取案例 id；没有就当空串，后面跳过。
        fid = r.get("id") or ""
        if fid in seen:
            # 此id已经在我们所需要的数据集中了，跳出本次循环
            continue
        # 边写边说：否则记入集合
        seen.add(fid)
        # 边写边说：库里有向量就用余弦来做相似度匹配
        if fid in id_to:
            # 边写边说：和问题向量计算其相似度，分数越高越像。
            s = cosine_sim(qv, id_to[fid]["vec"])
        else:
            # 此向量在数据库中匹配度不高，我们设置一个较低的分数
            s = 0.15
        rr = {k: v for k, v in r.items() if k != "vec"}
        # 边写边说：(分数, 案例) 成对扔进总表，后面统一排序截取。
        scored.append((s, rr))

    # 边写边说：按得分从高到低排，相似度最高的处理结果，在最前面。
    scored.sort(key=lambda x: x[0], reverse=True)
    # 边写边说：只留前 top_k 条，并写上 score，方便前端展示。
    best = [dict(score=float(s), **r) for s, r in scored[:top_k]]
    # 边写边说：把「用户原话 + 案例摘要 JSON」扔进模型，吐出一句总结。
    synthesis = generate_fault_summary(
        "用户现象：" + symptom + "\n历史相似案例：" + json.dumps(best, ensure_ascii=False)
    )
    # 边写边说：最后将匹配的数据结果和模型的总结封装返回
    return {"matches": best, "synthesis": synthesis}
```

**【大模型应用开发工程师 · 小结】**  
代码编写完成。配合已启动的 gRPC 与 Neo4j，可用客户端工具向流里推告警验证入库；前端侧栏调用 `POST /api/rag/search` 可看到 `matches` 与 `synthesis`。

**【大模型应用开发工程师 · 交接】**  
流式入库与 RAG 主路径演示完毕。接下来请 **AI 安全工程师**演示入站提示词护栏与模拟命令风险评估。

---

## 第四部分：AI 安全工程师 —— 入站护栏与命令评估

**【AI 安全工程师】**  
作为 AI 安全方向的工程师，我在本项目中负责**大模型能力边界的工程化**：在进入 RAG 与知识入库之前，对用户输入做**提示词注入与越狱风险**的 JSON 判别；对「运维模拟命令」单独走评估接口，由模型返回 **`risk_score`**，高于 **80** 即拦截，防止运维人员被误导执行高危命令。

下面我以**入站护栏、业务路由前置、命令评估接口**为技能点进行演示。

```python

# 边写边说：入站护栏：进 RAG / 知识库前先过 LLM，防止用户输入了高风险的提示词，触及大模型的安全边界
def ensure_user_prompt_safe(text: str, *, field_label: str = "输入") -> None:
    if not (text or "").strip():
        return
    result = llm_service.guard_user_prompt(text.strip())
    # 检查LLM服务是否链接正确
    raise_http_for_llm_error(
        result.get("_error"),
        no_model_detail="环节异常",
    )
    # 获取到模型返回的参数
    safe = result.get("safe", True)
    risk = result.get("risk", 0)
    # 检查风险值是否超出我们规定安全范围的阈值
    try:
        risk_i = int(float(risk))
    except (TypeError, ValueError):
        risk_i = 0
    reason = str(result.get("reason") or "疑似提示词注入或越狱尝试")
    # 存在风险，拦截掉，不允许再往rag数据进了，防止造成数据污染
    if (not safe) or risk_i >= 80:
        raise HTTPException(status_code=400, detail=f"{field_label}未通过安全校验（防提示词注入）：{reason}")


@router.post("/security/command-eval")
def command_eval(body: CommandEvalBody) -> dict:
    # 下面我们进行接口的设计，首先，我们调用我们刚刚写好的安全风险评估的方法
    result = llm_service.evaluate_shell_command_risk(body.target_server_id, body.command.strip())
    # 如果存在风险，我们就直接拦截在此处
    raise_http_for_llm_error(
        result.get("_error"),
        no_model_detail="命令风险评估需要可用的百炼（DASHSCOPE_API_KEY）或 Ollama。",
    )
    # 边写边说：提取风险分数
    try:
        risk = int(float(result.get("risk_score", 0)))
    except (TypeError, ValueError):
        risk = 0

    # 若存在风险则提取风险原因
    reason = str(result.get("reason") or "高危命令已拦截")
    # 提取出命令标签用于后期的运维审计
    category = str(result.get("category") or "")
    # 提取出命令输出
    simulated = str(result.get("simulated_stdout") or "")
    # 边写边说：越过 80 判高危，直接返回风险
    if risk > 80:
        raise HTTPException(status_code=403, detail=f"命令高危得分 {risk}，已拦截（阈值 80）：{reason}")
    # 边写边说：放行：结构化返回，前端 解析后直接展示表格/模拟终端。
    return {"allowed": True, "simulated": True, "risk_score": risk, "category": category, "reason": reason, "simulated_stdout": simulated, "target_server_id": body.target_server_id, "command": body.command.strip()}
```

**【AI 安全工程师 · 小结】**  
代码编写完成（直接交接演示即可）

**【AI 安全工程师 · 交接】**  
安全管线与前端对接演示完毕。我们可以回到大屏与侧栏做一次**端到端联防联调**，或由**前端开发工程师**作整场技能展示的收尾总结。

---

## 全场收尾（可选）

**【前端开发工程师】**  
技能展示环节到此：大屏完成**空间定位与选中协同**，后端完成**契约与拓扑种子**，大模型岗位完成**告警入库与 RAG 闭环**，AI 安全完成**入站与命令两道闸门**。至此我们完成了难定位、......的核心痛点，并且对AI运维安全进行了安全审计记录，实现了运维闭环