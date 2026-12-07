import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import * as THREE from "three";
import { APPROACH_SEC, ballAt, type Choreo, RIM, sample } from "./choreo";

const INK = "#16181c";
const LIGHT = "#f4f4f2";
const LINE = "#3c3f44";
const FLOOR = "#e7e2d8";
const PAINT = "#d9d2c4";
const ORANGE = "#d4732c";
const SKIN = "#b9a48f";

interface Props {
  choreo: Choreo;
  clock: () => number; // scene time in seconds
}

/** First-person half court: you are the defender guarding the ball. */
export function Scene({ choreo, clock }: Props) {
  return (
    <Canvas
      camera={{ fov: 72, near: 0.1, far: 80, position: [0, 2, 6] }}
      dpr={[1, 2]}
      gl={{ antialias: true }}
    >
      <color attach="background" args={["#f7f8f8"]} />
      <fog attach="fog" args={["#f7f8f8", 18, 34]} />
      <hemisphereLight args={["#ffffff", "#b8b2a6", 1.4]} />
      <directionalLight position={[4, 9, 6]} intensity={1.6} />
      <Court />
      <Hoop />
      {choreo.offense.map((_, i) =>
        i === choreo.subject ? (
          <Player key={i} choreo={choreo} index={i} clock={clock} offense />
        ) : (
          <group key={i}>
            <Player choreo={choreo} index={i} clock={clock} offense />
            <Player choreo={choreo} index={i} clock={clock} offense={false} />
          </group>
        ),
      )}
      <Ball choreo={choreo} clock={clock} />
      <CameraRig choreo={choreo} clock={clock} />
    </Canvas>
  );
}

function Court() {
  const lines = useMemo(() => courtLines(), []);
  return (
    <group>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0, 7.15]}>
        <planeGeometry args={[18, 17]} />
        <meshStandardMaterial color={FLOOR} roughness={0.85} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.002, 2.9]}>
        <planeGeometry args={[4.9, 5.8]} />
        <meshStandardMaterial color={PAINT} roughness={0.9} />
      </mesh>
      {lines.map((points, i) => (
        <primitive key={i} object={lineObject(points)} />
      ))}
    </group>
  );
}

function lineObject(points: THREE.Vector3[]) {
  const geometry = new THREE.BufferGeometry().setFromPoints(points);
  return new THREE.Line(geometry, new THREE.LineBasicMaterial({ color: LINE }));
}

function arc(cx: number, cz: number, r: number, from: number, to: number, n = 40) {
  return Array.from({ length: n + 1 }, (_, i) => {
    const a = from + ((to - from) * i) / n;
    return new THREE.Vector3(cx + Math.sin(a) * r, 0.004, cz + Math.cos(a) * r);
  });
}

function courtLines(): THREE.Vector3[][] {
  const v = (x: number, z: number) => new THREE.Vector3(x, 0.004, z);
  const corner = Math.asin(6.7 / 7.24);
  const cornerZ = RIM[2] + Math.cos(corner) * 7.24;
  return [
    [v(-7.6, 0), v(7.6, 0), v(7.6, 14.3), v(-7.6, 14.3), v(-7.6, 0)],
    [v(-2.45, 0), v(-2.45, 5.8), v(2.45, 5.8), v(2.45, 0)],
    arc(0, 5.8, 1.8, -Math.PI / 2, Math.PI / 2),
    [v(-6.7, 0), v(-6.7, cornerZ), ...arc(0, RIM[2], 7.24, -corner, corner), v(6.7, cornerZ), v(6.7, 0)],
    arc(0, RIM[2], 1.25, -Math.PI / 2, Math.PI / 2, 24),
    arc(0, 14.3, 1.8, -Math.PI / 2, Math.PI / 2).map((p) => new THREE.Vector3(p.x, p.y, 28.6 - p.z)),
  ];
}

function Hoop() {
  return (
    <group>
      <mesh position={[0, 1.7, -3.2]}>
        <boxGeometry args={[0.16, 3.4, 0.16]} />
        <meshStandardMaterial color={INK} />
      </mesh>
      <mesh position={[0, 3.35, 1.2]}>
        <boxGeometry args={[1.8, 1.05, 0.04]} />
        <meshStandardMaterial color="#ffffff" transparent opacity={0.3} depthWrite={false} />
      </mesh>
      <mesh position={[0, RIM[1], RIM[2]]} rotation-x={Math.PI / 2}>
        <torusGeometry args={[0.23, 0.02, 8, 32]} />
        <meshStandardMaterial color={ORANGE} />
      </mesh>
    </group>
  );
}

function numberTexture(text: string, dark: boolean) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d")!;
  ctx.fillStyle = dark ? INK : LIGHT;
  ctx.beginPath();
  ctx.arc(64, 64, 60, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = dark ? "#ffffff" : INK;
  ctx.font = "600 64px Inter Variable, system-ui, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, 64, 68);
  return new THREE.CanvasTexture(canvas);
}

interface PlayerProps {
  choreo: Choreo;
  index: number;
  clock: () => number;
  offense: boolean;
}

/** Offense in black with their number; your teammates in white, a step toward the rim. */
function Player({ choreo, index, clock, offense }: PlayerProps) {
  const ref = useRef<THREE.Group>(null);
  const jersey = choreo.offense[index].jersey;
  const texture = useMemo(() => (offense && jersey ? numberTexture(jersey, true) : null), [offense, jersey]);
  useFrame(() => {
    if (!ref.current) return;
    const [x, z] = sample(choreo.offense[index].keys, clock());
    if (offense) {
      ref.current.position.set(x, 0, z);
      return;
    }
    const dx = RIM[0] - x;
    const dz = RIM[2] - z;
    const d = Math.hypot(dx, dz) || 1;
    // The screener's defender sags back toward the rim so he never stands in your face.
    const gap = index === choreo.screener ? 2.2 : 1.1;
    ref.current.position.set(x + (dx / d) * gap, 0, z + (dz / d) * gap);
  });
  return (
    <group ref={ref}>
      <mesh position={[0, 0.95, 0]}>
        <capsuleGeometry args={[0.27, 1.1, 6, 14]} />
        <meshStandardMaterial color={offense ? INK : LIGHT} roughness={0.6} />
      </mesh>
      <mesh position={[0, 1.85, 0]}>
        <sphereGeometry args={[0.15, 18, 14]} />
        <meshStandardMaterial color={SKIN} roughness={0.7} />
      </mesh>
      {texture && (
        <sprite position={[0, 2.35, 0]} scale={[0.42, 0.42, 0.42]}>
          <spriteMaterial map={texture} depthTest={false} />
        </sprite>
      )}
    </group>
  );
}

function Ball({ choreo, clock }: { choreo: Choreo; clock: () => number }) {
  const ref = useRef<THREE.Mesh>(null);
  useFrame(() => {
    ref.current?.position.set(...ballAt(choreo, clock()));
  });
  return (
    <mesh ref={ref}>
      <sphereGeometry args={[0.12, 24, 18]} />
      <meshStandardMaterial color={ORANGE} roughness={0.65} />
    </mesh>
  );
}

/**
 * Your eyes: where the on-ball defender stands, between your man and the rim, at head height.
 * When it breaks, the view sweeps behind the basket so the finish happens in front of you.
 */
function CameraRig({ choreo, clock }: { choreo: Choreo; clock: () => number }) {
  const { camera } = useThree();
  const look = useRef(new THREE.Vector3(0, 1.3, 9));
  useFrame((_, delta) => {
    const t = clock();
    const [x, z] = sample(choreo.offense[choreo.subject].keys, Math.min(t, APPROACH_SEC));
    const dx = RIM[0] - x;
    const dz = RIM[2] - z;
    const d = Math.hypot(dx, dz) || 1;
    const back = Math.min(1.8, d * 0.4); // an arm's length plus a step: where a real defender stands
    const guard = new THREE.Vector3(x + (dx / d) * back, 1.85, z + (dz / d) * back);
    const reveal = new THREE.Vector3(x * 0.35, 3.6, -2.4);
    const u = smooth((t - APPROACH_SEC) / 0.9);
    const k = 1 - Math.exp(-delta * 4);
    camera.position.lerp(guard.lerp(reveal, u), k);

    const [bx, by, bz] = ballAt(choreo, t);
    const [sx, sz] = sample(choreo.offense[choreo.subject].keys, t);
    const man = new THREE.Vector3(sx, 1.2, sz);
    const ball = new THREE.Vector3(bx, Math.min(by, 2.6), bz);
    look.current.lerp(man.lerp(ball, 0.2 + 0.4 * u), k);
    camera.lookAt(look.current);
  });
  return null;
}

function smooth(u: number) {
  const v = Math.min(1, Math.max(0, u));
  return v * v * (3 - 2 * v);
}
