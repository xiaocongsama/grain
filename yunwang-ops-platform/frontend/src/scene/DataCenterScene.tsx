import { useFrame, ThreeEvent } from "@react-three/fiber";
import { Html } from "@react-three/drei";
import { useMemo, useRef, useState, useEffect } from "react";
import * as THREE from "three";
import type { ServerRow } from "../api";

type Props = {
  servers: ServerRow[];
  onInspect: (s: ServerRow) => void;
  focus: ServerRow | null;
};

/** 将真实 API 返回的机柜名映射到场景坐标，避免写死随机数；新上架设备只需扩展此表或改为后端下发坐标 */
const RACK_LAYOUT: Record<string, [number, number]> = {
  "RACK-A1": [-4, -2],
  "RACK-B2": [2, 1],
  "RACK-C1": [6, -1],
};

export function DataCenterScene({ servers, onInspect, focus }: Props) {
  const agentRef = useRef<THREE.Mesh>(null);
  const [agentTarget, setAgentTarget] = useState(new THREE.Vector3(0, 0.5, 0));
  const serverMeshes = useMemo(() => {
    return servers.map((s, i) => {
      const rack = s.rack in RACK_LAYOUT ? s.rack : "RACK-B2";
      const [bx, bz] = RACK_LAYOUT[rack];
      const slot = (i % 4) * 0.9;
      const pos: [number, number, number] = [bx + slot * 0.2, 1.2, bz + slot];
      return { s, pos };
    });
  }, [servers]);

  useFrame((_, delta) => {
    if (!agentRef.current) return;
    agentRef.current.position.lerp(agentTarget, Math.min(1, delta * 2.2));
  });

  useEffect(() => {
    if (!focus) return;
    const m = serverMeshes.find((x) => x.s.id === focus.id);
    if (m) setAgentTarget(new THREE.Vector3(m.pos[0] + 1.1, 0.55, m.pos[2] + 0.8));
  }, [focus, serverMeshes]);

  const onRackClick = (e: ThreeEvent<MouseEvent>, row: ServerRow) => {
    e.stopPropagation();
    onInspect(row);
    const m = serverMeshes.find((x) => x.s.id === row.id);
    if (m) setAgentTarget(new THREE.Vector3(m.pos[0] + 1.1, 0.55, m.pos[2] + 0.8));
  };

  return (
    <>
      <mesh ref={agentRef} position={[0, 0.5, 0]}>
        <sphereGeometry args={[0.32, 24, 24]} />
        <meshStandardMaterial color="#ff3355" emissive="#440011" emissiveIntensity={0.6} />
      </mesh>
      {serverMeshes.map(({ s, pos }) => (
        <group key={s.id} position={pos}>
          <mesh onClick={(ev) => onRackClick(ev, s)} castShadow receiveShadow>
            <boxGeometry args={[0.9, 2.2, 0.9]} />
            <meshStandardMaterial
              color={focus?.id === s.id ? "#4af" : "#2c5caa"}
              metalness={0.35}
              roughness={0.45}
            />
          </mesh>
          <Html position={[0, 1.35, 0]} center style={{ pointerEvents: "none" }}>
            <div
              style={{
                fontSize: 11,
                color: "#cfe4ff",
                whiteSpace: "nowrap",
                textShadow: "0 0 6px #000",
              }}
            >
              {s.name}
            </div>
          </Html>
        </group>
      ))}
    </>
  );
}
