// Short.tsx - Blender render + cut transitions + explainer graphics + captions + soundtrack.
// Everything per-video lives in ./data.ts.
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
  BADGES,
  CAPTION,
  CONFETTI,
  CROSSES,
  CUES,
  CUTS,
  DURATION,
  FPS,
  HUD,
  KEYWORDS,
  LABELS,
  MUSIC_SRC,
  MUSIC_TAIL_VOL,
  MUSIC_VOL,
  QUESTIONS,
  SHAKE,
  SHUTTERS,
  SPARKLES,
  SPEEDLINES,
  VIDEO_SRC,
  VO_END,
  VO_SRC,
  type Cue,
  type TransitionKind,
} from "./data";

const { fontFamily } = loadFont("normal", { weights: ["800"], subsets: ["latin"] });
const captions = captionsJson as Caption[];

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ------------------------------------------------------------------ transitions on the base video
// frames before / after the cut. mist is slow on purpose: the fog hides the join. none = the render already hides it.
const spanOf = (k: TransitionKind): [number, number] => (k === "mist" ? [13, 17] : k === "none" ? [0, 0] : [4, 6]);

function cutState(frame: number) {
  for (const c of CUTS) {
    const [PRE, POST] = spanOf(c.kind);
    if (frame >= c.at - PRE && frame < c.at) {
      return { kind: c.kind, cut: c, phase: "out" as const, p: (frame - (c.at - PRE) + 1) / PRE };
    }
    if (frame >= c.at && frame < c.at + POST) {
      return { kind: c.kind, cut: c, phase: "in" as const, p: 1 - (frame - c.at) / POST };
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
    if (st.kind === "mist") {
      scale = 1 + 0.07 * e;
      blur = 5 * e;
    } else if (st.kind === "zoom" || st.kind === "flash" || st.kind === "dip") {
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
        <OffthreadVideo src={staticFile(VIDEO_SRC)} muted style={{ width: "100%", height: "100%" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CutFlash: React.FC = () => {
  const frame = useCurrentFrame();
  const st = cutState(frame);
  if (!st || st.kind === "mist") return null;
  let color = "255,255,255";
  let op = 0;
  if (st.kind === "flash") op = st.phase === "in" ? 0.85 * st.p : 0.4 * st.p;
  else if (st.kind === "dip") {
    color = "15,10,10";
    op = st.phase === "in" ? 0.7 * st.p : 0.6 * st.p;
  } else op = st.phase === "in" ? 0.16 * st.p : 0.08 * st.p;
  return <AbsoluteFill style={{ backgroundColor: `rgba(${color},${op})` }} />;
};

// fog / steam / smoke that rolls over the frame, hides the cut, then opens up. colour per cut (white mist, dark smoke, dust)
const Mist: React.FC = () => {
  const frame = useCurrentFrame();
  const st = cutState(frame);
  if (!st || st.kind !== "mist") return null;
  const color = st.cut.color ?? "#EEF3F7";
  const t = frame - st.cut.at;
  const cover = Easing.inOut(Easing.quad)(st.p);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {Array.from({ length: 22 }).map((_, i) => {
        const r = (k: string) => random(`m${st.cut.at}-${i}-${k}`);
        const size = 700 + r("s") * 700;
        const grow = interpolate(cover, [0, 1], [0.45, 1.25]);
        const x = r("x") * 1080 + t * (r("vx") - 0.35) * 16;
        const y = r("y") * 1920 - t * (3 + r("vy") * 9);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - size / 2,
              top: y - size / 2,
              width: size,
              height: size * 0.8,
              transform: `scale(${grow}) rotate(${r("r") * 360 + t}deg)`,
              opacity: Math.min(0.9, cover * (0.6 + r("o") * 0.4)),
              background: `radial-gradient(closest-side, ${color} 0%, ${color}CC 35%, ${color}00 100%)`,
            }}
          />
        );
      })}
      <AbsoluteFill style={{ backgroundColor: color, opacity: cover ** 7 }} />
    </AbsoluteFill>
  );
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

// ------------------------------------------------------------------ step badges, crosses, question marks, shutter
const pop = (t: number) => interpolate(t, [0, 4, 7], [0.2, 1.14, 1], clamp);

const Badges: React.FC = () => {
  const frame = useCurrentFrame();
  const b = BADGES.find(([a, z]) => frame >= a && frame < z);
  if (!b) return null;
  const [a, z, num, label] = b;
  const op = interpolate(frame, [a, a + 2, z - 4, z], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", opacity: op, fontFamily, fontWeight: 800 }}>
      <div
        style={{
          marginTop: 250,
          display: "flex",
          alignItems: "center",
          gap: 26,
          padding: "16px 46px 16px 16px",
          borderRadius: 90,
          background: "#FFD84A",
          border: "9px solid #120c0c",
          boxShadow: "0 10px 0 rgba(0,0,0,0.4)",
          transform: `scale(${pop(frame - a)})`,
        }}
      >
        <div
          style={{
            width: 118, height: 118, borderRadius: 60, background: "#E0352B", color: "white",
            fontSize: 84, lineHeight: "118px", textAlign: "center", border: "7px solid #120c0c", boxSizing: "content-box",
          }}
        >
          {num}
        </div>
        <div style={{ fontSize: label.length > 12 ? 58 : 72, color: "#120c0c", whiteSpace: "nowrap" }}>{label}</div>
      </div>
    </AbsoluteFill>
  );
};

const Crosses: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      {CROSSES.map(([a, z, x, y, size], i) => {
        if (frame < a || frame >= z) return null;
        const t = frame - a;
        const l1 = interpolate(t, [0, 3], [0, 1], clamp);
        const l2 = interpolate(t, [3, 6], [0, 1], clamp);
        const op = interpolate(frame, [z - 4, z], [0.94, 0], clamp);
        const L = (k: number, sx: number, w: number, c: string) => (
          <line x1={-40 * sx} y1={-40} x2={-40 * sx + 80 * sx * k} y2={-40 + 80 * k} stroke={c} strokeWidth={w} strokeLinecap="round" />
        );
        return (
          <svg key={i} width={size} height={size} viewBox="-50 -50 100 100"
            style={{ position: "absolute", left: x - size / 2, top: y - size / 2, opacity: op, overflow: "visible", transform: `scale(${1 + 0.02 * Math.sin(t)})` }}>
            {L(l1, 1, 19, "#120c0c")}
            {l2 > 0 ? L(l2, -1, 19, "#120c0c") : null}
            {L(l1, 1, 13, "#F0322B")}
            {l2 > 0 ? L(l2, -1, 13, "#F0322B") : null}
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};

const Questions: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ fontFamily, fontWeight: 800 }}>
      {QUESTIONS.map(([a, z, x, y, size], i) => {
        if (frame < a || frame >= z) return null;
        const t = frame - a;
        const op = interpolate(frame, [z - 5, z], [1, 0], clamp);
        return (
          <div key={i}
            style={{
              position: "absolute", left: x - size / 2, top: y - size / 2, width: size, textAlign: "center", fontSize: size, lineHeight: 1, opacity: op,
              color: i === 1 ? "#FFFFFF" : "#FFD84A", WebkitTextStroke: "18px #120c0c", paintOrder: "stroke fill",
              transform: `translateY(${Math.sin(t / 7 + i) * 16}px) rotate(${(i - 1) * 12 + Math.sin(t / 9 + i * 2) * 6}deg) scale(${pop(t)})`,
            }}
          >
            ?
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Shutter: React.FC = () => {
  const frame = useCurrentFrame();
  const f = SHUTTERS.find((k) => frame >= k && frame < k + 7);
  if (f === undefined) return null;
  return <AbsoluteFill style={{ backgroundColor: `rgba(255,255,255,${interpolate(frame - f, [0, 1, 7], [0.5, 0.8, 0], clamp)})` }} />;
};

// ------------------------------------------------------------------ explainer graphics: pill labels with a pointer, progress HUD
const Labels: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ fontFamily, fontWeight: 800 }}>
      {LABELS.map((l, i) => {
        if (frame < l.from || frame >= l.to) return null;
        const t = frame - l.from;
        const op = interpolate(frame, [l.to - 5, l.to], [1, 0], clamp);
        const draw = interpolate(t, [3, 9], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
        const c = l.color ?? "#4FD8FF";
        const [px, py] = l.point ?? [l.x, l.y];
        return (
          <React.Fragment key={i}>
            {l.point ? (
              <svg width={1080} height={1920} style={{ position: "absolute", opacity: op }}>
                <line x1={px} y1={py} x2={px + (l.x - px) * draw} y2={py + (l.y - py) * draw} stroke={c} strokeWidth={6} strokeLinecap="round" />
                <circle cx={px} cy={py} r={interpolate(t, [0, 4], [0, 13], clamp)} fill="white" stroke={c} strokeWidth={6} />
              </svg>
            ) : null}
            <div style={{ position: "absolute", left: l.x, top: l.y, opacity: op, transform: `translate(-50%,-50%) scale(${pop(t - (l.point ? 5 : 0))})` }}>
              <div
                style={{
                  display: "flex", alignItems: "center", gap: 14, padding: "12px 30px 12px 20px", borderRadius: 60, whiteSpace: "nowrap",
                  background: "rgba(12,18,28,0.86)", border: `5px solid ${c}`, color: "white", fontSize: 44, boxShadow: `0 0 26px ${c}66`,
                }}
              >
                <div style={{ width: 24, height: 24, borderRadius: 12, background: c }} />
                {l.text}
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};

// small route profile at the top that shows how far the story has come
const Hud: React.FC = () => {
  const frame = useCurrentFrame();
  if (!HUD || frame < HUD.from || frame >= HUD.to) return null;
  const W = 620;
  const H = 120;
  const pts = HUD.profile.map(([x, y]) => [x * W, H - y * H] as const);
  const at = (p: number) => {
    const x = p * W;
    const k = Math.max(0, Math.min(pts.length - 2, pts.findIndex((q) => q[0] > x) - 1));
    const [a, b] = [pts[k], pts[k + 1]];
    return [x, interpolate(x, [a[0], b[0]], [a[1], b[1]], clamp)] as const;
  };
  const p = interpolate(frame, HUD.progress.map((q) => q[0]), HUD.progress.map((q) => q[1]), clamp);
  const [mx, my] = at(Math.min(0.999, p));
  const line = pts.map((q) => q.join(",")).join(" ");
  const op = interpolate(frame, [HUD.from, HUD.from + 8, HUD.to - 8, HUD.to], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", opacity: op, fontFamily, fontWeight: 800 }}>
      <div style={{ marginTop: 150, padding: "26px 34px 16px", borderRadius: 34, background: "rgba(12,18,28,0.55)" }}>
        <svg width={W} height={H + 44} style={{ overflow: "visible", display: "block" }}>
          <defs>
            <clipPath id="done">
              <rect x={0} y={-30} width={mx} height={H + 60} />
            </clipPath>
          </defs>
          <polyline points={line} fill="none" stroke="rgba(255,255,255,0.4)" strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" />
          <polyline points={line} fill="none" stroke="#FFD84A" strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" clipPath="url(#done)" />
          {HUD.marks.map(([q, label], i) => {
            const [x, y] = at(Math.min(0.999, q));
            return (
              <g key={i}>
                <circle cx={x} cy={y} r={9} fill={p >= q ? "#FFD84A" : "white"} />
                <text x={x} y={H + 38} textAnchor={q > 0.9 ? "end" : q < 0.1 ? "start" : "middle"} fontSize={28} fill="white">
                  {label}
                </text>
              </g>
            );
          })}
          <circle cx={mx} cy={my} r={17 + Math.sin(frame / 5) * 2} fill="#E0352B" stroke="white" strokeWidth={6} />
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ captions (1-3 words at a time)
const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9-]/g, "");

// group words into short phrases: up to CAPTION.words, never across punctuation or a pause
type Group = { words: string[]; startMs: number; endMs: number };
const groups: Group[] = [];
for (const c of captions) {
  const w = c.text.trim();
  const g = groups[groups.length - 1];
  const joined = g ? [...g.words, w].join(" ") : "";
  if (
    g && g.words.length < CAPTION.words && joined.length <= CAPTION.maxChars &&
    !/[.,!?;:…]$/.test(g.words[g.words.length - 1]) && c.startMs - g.endMs < 300
  ) {
    g.words.push(w);
    g.endMs = c.endMs;
  } else groups.push({ words: [w], startMs: c.startMs, endMs: c.endMs });
}

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const ms = (frame / FPS) * 1000;
  const g = groups.find((q, i) => {
    const next = groups[i + 1];
    return ms >= q.startMs && ms < (next ? Math.min(next.startMs, q.endMs + 450) : q.endMs + 600);
  });
  if (!g) return null;
  const t = frame - Math.round((g.startMs / 1000) * FPS);
  const sc = interpolate(t, [0, 2, 4], [0.82, 1.06, 1.0], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center" }}>
      <div
        style={{
          position: "absolute",
          top: CAPTION.top,
          width: "100%",
          textAlign: "center",
          transform: `scale(${sc})`,
          fontFamily,
          fontWeight: 800,
          fontSize: CAPTION.size,
          letterSpacing: 0.5,
          color: CAPTION.color,
          WebkitTextStroke: `${CAPTION.stroke}px #120c0c`,
          paintOrder: "stroke fill",
          textShadow: "0 5px 14px rgba(0,0,0,0.55)",
          lineHeight: 1,
          whiteSpace: "pre",
        }}
      >
        {g.words.map((w, i) => (
          <span key={i} style={{ color: KEYWORDS.has(norm(w)) ? CAPTION.keyColor : undefined }}>
            {(i ? " " : "") + w}
          </span>
        ))}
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

// music: low under the voice, rises after VO_END, fades out at the end
const musicVolume = (f: number) => {
  const tail = Math.min(Math.max(VO_END, 13), DURATION - 19);
  return interpolate(f, [0, 12, tail, tail + 6, DURATION - 12, DURATION], [0, MUSIC_VOL, MUSIC_VOL, MUSIC_TAIL_VOL, MUSIC_TAIL_VOL, 0], clamp);
};

const Soundtrack: React.FC = () => (
  <>
    {VO_SRC ? <Audio src={staticFile(VO_SRC)} volume={1} /> : null}
    {MUSIC_SRC ? <Audio src={staticFile(MUSIC_SRC)} volume={musicVolume} /> : null}
    {CUES.map((c, i) => (
      <CueAudio key={i} cue={c} />
    ))}
  </>
);

export const Short: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <VideoLayer />
    <Vignette />
    <SpeedLines />
    <Sparkles />
    <Confetti />
    <Shutter />
    <Labels />
    <CutFlash />
    <Mist />
    <Questions />
    <Crosses />
    <Badges />
    <Hud />
    <Captions />
    <Soundtrack />
  </AbsoluteFill>
);
