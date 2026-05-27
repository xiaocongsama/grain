import { Canvas } from "@react-three/fiber";
import { OrbitControls, Grid } from "@react-three/drei";
import { Suspense, useEffect, useState } from "react";
import { DataCenterScene } from "./scene/DataCenterScene";
import { CommandSimFab } from "./ui/CommandSimFab";
import { KnowledgePanel } from "./ui/KnowledgePanel";
import type { ServerRow } from "./api";

export default function App() {
  const [servers, setServers] = useState<ServerRow[]>([]);
  const [pick, setPick] = useState<ServerRow | null>(null);

  useEffect(() => {
    const load = async () => {
      const r = await fetch("/api/servers");
      const j = await r.json();
      setServers(j.items ?? []);
    };
    load();
    const t = setInterval(load, 8000);
    return () => clearInterval(t);
  }, []);

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 380px", height: "100%" }}>
      <div style={{ position: "relative" }}>
        <Canvas camera={{ position: [12, 10, 12], fov: 50 }}>
          <color attach="background" args={["#050810"]} />
          <ambientLight intensity={0.35} />
          <directionalLight position={[20, 30, 10]} intensity={1.2} />
          <Suspense fallback={null}>
            <Grid
              infiniteGrid
              sectionColor="#1c3d6e"
              cellColor="#10294d"
              sectionSize={4}
              cellSize={1}
            />
            <DataCenterScene servers={servers} onInspect={setPick} focus={pick} />
          </Suspense>
          <OrbitControls makeDefault maxPolarAngle={Math.PI / 2.15} />
        </Canvas>
        <div
          style={{
            position: "absolute",
            left: 16,
            top: 16,
            background: "rgba(10,18,40,0.85)",
            padding: "10px 14px",
            borderRadius: 8,
            border: "1px solid #2a4a7a",
            maxWidth: 420,
          }}
        >
          <div style={{ fontWeight: 700, marginBottom: 6 }}>云网运维数字孪生 · 智能体巡检</div>
          <div style={{ fontSize: 13, opacity: 0.9, lineHeight: 1.45 }}>
            红点为巡检智能体；点击机架柱查看该节点实时画像。告警由 5G 网关侧 gRPC 流式进入后端，写入 Neo4j，与历史故障图谱联合分析。
          </div>
        </div>
      </div>
      <KnowledgePanel server={pick} onClear={() => setPick(null)} />
      <CommandSimFab selectedServerId={pick?.id ?? null} />
    </div>
  );
}
