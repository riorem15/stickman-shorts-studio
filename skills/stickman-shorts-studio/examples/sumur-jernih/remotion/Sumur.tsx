import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  OffthreadVideo,
  random,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import type { Caption } from "@remotion/captions";
import captionsJson from "../public/captions.json";
import {
  CONFETTI,
  CUES,
  CUTS,
  DURATION,
  FPS,
  KEYWORDS,
  SHAKE,
  SPARKLES,
  SPEEDLINES,
  type Cue,
} from "./data";

const { fontFamily } = loadFont("normal", { weights: ["800"], subsets: ["latin"] });
const captions = captionsJson as Caption[];

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ------------------------------------------------------------------ transitions on the base video
const PRE = 4;
const POST = 6;

function cutState(frame: number) {
  for (const c of CUTS) {
    if (frame >= c.at - PRE && frame < c.at) {
      return { kind: c.kind, phase: "out" as const, p: (frame - (c.at - PRE) + 1) / PRE };
    }
    if (frame >= c.at && frame < c.at + POST) {
      return { kind: c.kind, phase: "in" as const, p: 1 - (frame - c.at) / POST };
    }
  }
  return null;
}

const VideoLayer: React.FC = () => {
  const frame = useCurrentFrame();
  const st = cutState(frame);
  let scale = 1;
  let tx = 0;
  let blur = 0;
  if (st) {
    const e = st.phase === "out" ? Easing.in(Easing.quad)(st.p) : Easing.out(Easing.quad)(st.p) ** 1.4;
    if (st.kind === "zoom" || st.kind === "flash" || st.kind === "dip") {
      scale = 1 + 0.24 * e;
      blur = 9 * e;
    } else {
      const dir = st.kind === "whipL" ? -1 : 1;
      scale = 1.18 + 0.12 * e;
      tx = (st.phase === "out" ? dir : -dir) * 175 * e;
      blur = 14 * e;
    }
  }
  // shake
  let sx = 0;
  let sy = 0;
  for (const [a, b, amp] of SHAKE) {
    if (frame >= a && frame < b) {
      const k = b - a < 20 ? interpolate(frame, [a, b], [1, 0], clamp) : 1;
      sx += (random(`sx${frame}`) - 0.5) * 2 * amp * k;
      sy += (random(`sy${frame}`) - 0.5) * 2 * amp * k;
    }
  }
  if (sx || sy) scale = Math.max(scale, 1.03);
  return (
    <AbsoluteFill style={{ backgroundColor: "#111" }}>
      <AbsoluteFill
        style={{
          transform: `translate(${tx + sx}px, ${sy}px) scale(${scale})`,
          filter: blur > 0.2 ? `blur(${blur.toFixed(2)}px)` : undefined,
        }}
      >
        <OffthreadVideo src={staticFile("render/sumur.mp4")} muted style={{ width: "100%", height: "100%" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CutFlash: React.FC = () => {
  const frame = useCurrentFrame();
  const st = cutState(frame);
  if (!st) return null;
  let color = "255,255,255";
  let op = 0;
  if (st.kind === "flash") op = st.phase === "in" ? 0.85 * st.p : 0.4 * st.p;
  else if (st.kind === "dip") {
    color = "15,10,10";
    op = st.phase === "in" ? 0.7 * st.p : 0.6 * st.p;
  } else op = st.phase === "in" ? 0.16 * st.p : 0.08 * st.p;
  return <AbsoluteFill style={{ backgroundColor: `rgba(${color},${op})` }} />;
};

// ------------------------------------------------------------------ overlays
const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      background: "radial-gradient(ellipse 75% 62% at 50% 46%, rgba(0,0,0,0) 62%, rgba(20,10,30,0.28) 100%)",
    }}
  />
);

const Star: React.FC<{ size: number; color?: string }> = ({ size, color = "#FFFFFF" }) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={{ overflow: "visible" }}>
    <path
      d="M0,-50 C6,-10 10,-6 50,0 C10,6 6,10 0,50 C-6,10 -10,6 -50,0 C-10,-6 -6,-10 0,-50 Z"
      fill={color}
      style={{ filter: "drop-shadow(0 0 10px rgba(255,240,170,0.95)) drop-shadow(0 0 22px rgba(255,220,120,0.7))" }}
    />
  </svg>
);

const Sparkles: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      {SPARKLES.map(([f, x, y, size], i) => {
        const t = frame - f;
        if (t < 0 || t > 16) return null;
        const sc = interpolate(t, [0, 5, 16], [0, 1.15, 0], { ...clamp, easing: Easing.out(Easing.quad) });
        const rot = interpolate(t, [0, 16], [0, 50]);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - size / 2,
              top: y - size / 2,
              transform: `scale(${sc}) rotate(${rot}deg)`,
            }}
          >
            <Star size={size} color={i % 3 === 1 ? "#FFF4C2" : "#FFFFFF"} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const CONFETTI_COLORS = ["#E0352B", "#F2C21B", "#2E9E9A", "#2648B8", "#8E5BD0", "#3BB54A", "#FFFFFF", "#E8A21C"];

const Confetti: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {CONFETTI.map(([f0, dur], b) => {
        const t = frame - f0;
        if (t < 0 || t > dur + 20) return null;
        return Array.from({ length: 95 }).map((_, i) => {
          const r = (k: string) => random(`c${b}-${i}-${k}`);
          const side = i % 2 === 0 ? -1 : 1;
          const x0 = side < 0 ? -40 : 1120;
          const y0 = 1150 + r("y") * 300;
          const vx = side * -(9 + r("vx") * 22);
          const vy = -(26 + r("vy") * 22);
          const g = 1.15;
          const x = x0 + vx * t * (1 - t / (dur * 4));
          const y = y0 + vy * t + 0.5 * g * t * t;
          const rot = r("r") * 360 + t * (8 + r("rs") * 14) * side;
          const w = 22 + r("w") * 20;
          const op = interpolate(t, [dur, dur + 20], [1, 0], clamp);
          return (
            <div
              key={`${b}-${i}`}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: w,
                height: w * 0.55,
                backgroundColor: CONFETTI_COLORS[i % CONFETTI_COLORS.length],
                borderRadius: 3,
                transform: `rotate(${rot}deg) scaleY(${Math.cos((t + i) * 0.35)})`,
                opacity: op,
                boxShadow: "0 0 0 2px rgba(36,28,28,0.55)",
              }}
            />
          );
        });
      })}
    </AbsoluteFill>
  );
};

const SpeedLines: React.FC = () => {
  const frame = useCurrentFrame();
  const win = SPEEDLINES.find(([a, b]) => frame >= a && frame < b);
  if (!win) return null;
  const [a, b] = win;
  const op = interpolate(frame, [a, a + 3, b - 5, b], [0, 0.9, 0.9, 0], clamp);
  const lines = Array.from({ length: 46 }).map((_, i) => {
    const ang = (i / 46) * Math.PI * 2 + random(`sl${i}-${Math.floor(frame / 2)}`) * 0.08;
    const inner = 560 + random(`sli${i}-${Math.floor(frame / 2)}`) * 260;
    const outer = 1500;
    const w = 0.012 + random(`slw${i}`) * 0.018;
    const p = (r: number, da: number) => `${540 + Math.cos(ang + da) * r},${900 + Math.sin(ang + da) * r}`;
    return <polygon key={i} points={`${p(inner, 0)} ${p(outer, w)} ${p(outer, -w)}`} fill="white" />;
  });
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        {lines}
      </svg>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ captions (one word at a time)
const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9-]/g, "");

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const ms = (frame / FPS) * 1000;
  let idx = -1;
  for (let i = 0; i < captions.length; i++) {
    const c = captions[i];
    const next = captions[i + 1];
    const end = next ? Math.min(next.startMs, c.endMs + 450) : c.endMs + 600;
    if (ms >= c.startMs && ms < end) {
      idx = i;
      break;
    }
  }
  if (idx < 0) return null;
  const c = captions[idx];
  const startF = Math.round((c.startMs / 1000) * FPS);
  const t = frame - startF;
  const sc = interpolate(t, [0, 2, 4], [0.78, 1.08, 1.0], clamp);
  const word = c.text.trim();
  const key = KEYWORDS.has(norm(word));
  return (
    <AbsoluteFill style={{ alignItems: "center" }}>
      <div
        style={{
          position: "absolute",
          top: 1210,
          width: "100%",
          textAlign: "center",
          transform: `scale(${sc})`,
          fontFamily,
          fontWeight: 800,
          fontSize: 100,
          letterSpacing: 1,
          color: key ? "#FFD84A" : "#FFFFFF",
          WebkitTextStroke: "16px #120c0c",
          paintOrder: "stroke fill",
          textShadow: "0 7px 0 rgba(0,0,0,0.45)",
          lineHeight: 1,
        }}
      >
        {word}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ audio
const CueAudio: React.FC<{ cue: Cue }> = ({ cue }) => {
  const dur = cue.dur ?? Math.min(DURATION - cue.from, 6 * FPS);
  const fi = cue.fadeIn ?? 0;
  const fo = cue.fadeOut ?? 0;
  return (
    <Sequence from={cue.from} durationInFrames={dur} layout="none">
      <Audio
        src={staticFile(cue.src)}
        trimBefore={cue.trim ? Math.round(cue.trim * FPS) : undefined}
        loop={cue.loop}
        playbackRate={cue.rate ?? 1}
        volume={(f) => {
          let v = cue.vol;
          if (fi > 0) v *= interpolate(f, [0, fi], [0, 1], clamp);
          if (fo > 0) v *= interpolate(f, [dur - fo, dur], [1, 0], clamp);
          return v;
        }}
      />
    </Sequence>
  );
};

const Soundtrack: React.FC = () => (
  <>
    <Audio src={staticFile("audio/vo.mp3")} volume={1} />
    <Audio
      src={staticFile("audio/music.mp3")}
      volume={(f) =>
        interpolate(f, [0, 12, 1412, 1418, 1428, 1440], [0, 0.11, 0.11, 0.22, 0.22, 0], {
          ...clamp,
        })
      }
    />
    {CUES.map((c, i) => (
      <CueAudio key={i} cue={c} />
    ))}
  </>
);

export const Sumur: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <VideoLayer />
    <Vignette />
    <SpeedLines />
    <Sparkles />
    <Confetti />
    <CutFlash />
    <Captions />
    <Soundtrack />
  </AbsoluteFill>
);
