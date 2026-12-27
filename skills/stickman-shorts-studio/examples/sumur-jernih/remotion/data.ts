// Timeline data for "Sumur Jernih" (30 fps, 1440 frames)
export const FPS = 30;
export const DURATION = 1440;

// shot start frames (cuts) - must match produksi/sumur/blender/build.py
export const SHOTS: Record<string, [number, number]> = {
  S01: [0, 79], S02: [79, 138], S03: [138, 201], S04: [201, 233], S05: [233, 274],
  S06: [274, 331], S07: [331, 403], S08: [403, 449], S09: [449, 497], S10: [497, 554],
  S11: [554, 612], S12: [612, 672], S13: [672, 746], S14: [746, 809], S15: [809, 867],
  S16: [867, 912], S17: [912, 973], S18: [973, 1034], S19: [1034, 1112], S20: [1112, 1215],
  S21: [1215, 1262], S22: [1262, 1324], S23: [1324, 1440],
};

export type TransitionKind = "zoom" | "whipL" | "whipR" | "flash" | "dip";
// one transition per cut (the frame where the new shot starts)
export const CUTS: { at: number; kind: TransitionKind }[] = [
  { at: 79, kind: "whipL" },
  { at: 138, kind: "zoom" },
  { at: 201, kind: "whipR" },
  { at: 233, kind: "zoom" },
  { at: 274, kind: "whipL" },
  { at: 331, kind: "zoom" },
  { at: 403, kind: "flash" },
  { at: 449, kind: "zoom" },
  { at: 497, kind: "dip" },
  { at: 554, kind: "zoom" },
  { at: 612, kind: "whipR" },
  { at: 672, kind: "whipL" },
  { at: 746, kind: "zoom" },
  { at: 809, kind: "whipR" },
  { at: 867, kind: "zoom" },
  { at: 912, kind: "dip" },
  { at: 973, kind: "whipL" },
  { at: 1034, kind: "zoom" },
  { at: 1112, kind: "whipR" },
  { at: 1215, kind: "zoom" },
  { at: 1262, kind: "flash" },
  { at: 1324, kind: "whipL" },
];

// keywords drawn in yellow in the captions
export const KEYWORDS = new Set([
  "jauh", "bermil-mil", "sungai", "capek", "sumur", "5", "meter", "selamat", "dekat", "kemarau",
  "surut", "keruh", "mengebor", "mesin", "bor", "pipa", "pompa", "bak", "mandimu", "jernih",
]);

export type Cue = {
  src: string;
  from: number; // frame
  dur?: number; // frames (default: whole file / until end)
  vol: number;
  trim?: number; // seconds to skip at the start of the file
  fadeIn?: number; // frames
  fadeOut?: number; // frames
  loop?: boolean;
  rate?: number;
};

const s = (f: string) => `audio/sfx/${f}.mp3`;

// whooshes on every cut (start a few frames early so the peak lands on the cut)
const WHOOSH = ["swipe-whoosh_b7ae7822", "swoosh-air", "cartoony-whooshes_0453066f"];
const whooshCues: Cue[] = CUTS.map((c, i) => ({
  src: s(c.kind === "flash" ? "deep-whoosh" : WHOOSH[i % 2]),
  from: Math.max(0, c.at - (c.kind === "flash" ? 8 : 5)),
  dur: c.kind === "flash" ? 40 : 18,
  vol: c.kind === "flash" ? 0.35 : 0.3,
  fadeOut: 6,
}));

export const CUES: Cue[] = [
  // --- beds / ambiences
  { src: s("birds"), from: 0, dur: 233, vol: 0.16, fadeIn: 10, fadeOut: 20, loop: true },
  { src: s("footsteps-dirt"), from: 79, dur: 122, vol: 0.34, trim: 2.0, fadeIn: 4, fadeOut: 8 },
  { src: s("river"), from: 190, dur: 60, vol: 0.38, trim: 3, fadeIn: 8, fadeOut: 14 },
  { src: s("birds"), from: 233, dur: 41, vol: 0.12, trim: 6, fadeOut: 10 },
  { src: s("birds"), from: 274, dur: 223, vol: 0.12, trim: 2, fadeIn: 8, fadeOut: 15, loop: true },
  { src: s("cicadas"), from: 497, dur: 175, vol: 0.3, trim: 4, fadeIn: 8, fadeOut: 15 },
  { src: s("birds"), from: 672, dur: 543, vol: 0.1, trim: 1, fadeIn: 15, fadeOut: 10, loop: true },
  { src: s("diesel-idle"), from: 672, dur: 137, vol: 0.42, fadeIn: 6, fadeOut: 10 },
  { src: s("quake-rumble"), from: 746, dur: 63, vol: 0.45, trim: 1, fadeIn: 6, fadeOut: 10 },
  { src: s("motorpump-idle"), from: 1112, dur: 103, vol: 0.32, fadeIn: 8, fadeOut: 10, loop: true },
  { src: s("brook"), from: 1130, dur: 132, vol: 0.32, fadeIn: 15, fadeOut: 10 },
  { src: s("pour-bucket"), from: 1215, dur: 109, vol: 0.5, trim: 3, fadeIn: 4, fadeOut: 12 },
  { src: s("motorpump-idle"), from: 1324, dur: 116, vol: 0.16, fadeIn: 8, fadeOut: 20, loop: true },
  { src: s("brook"), from: 1324, dur: 116, vol: 0.2, trim: 2, fadeIn: 8, fadeOut: 20 },
  { src: s("birds"), from: 1324, dur: 116, vol: 0.12, trim: 5, fadeIn: 8, fadeOut: 20 },
  // --- one shots
  { src: s("splash-big"), from: 211, vol: 0.55 },
  { src: s("shovel-3"), from: 276, vol: 0.6 },
  { src: s("shovel-2"), from: 295, vol: 0.6 },
  { src: s("shovel-3"), from: 314, vol: 0.55 },
  { src: s("swoosh-air"), from: 334, vol: 0.45 },
  { src: s("pop2"), from: 348, vol: 0.8 },
  { src: s("tada"), from: 403, vol: 0.5 },
  { src: s("party-horn"), from: 405, vol: 0.38 },
  { src: s("splash-small"), from: 451, vol: 0.32 },
  { src: s("sparkle-star"), from: 458, vol: 0.45 },
  { src: s("slide-whistle"), from: 562, vol: 0.45, rate: 0.8 },
  { src: s("splash-small"), from: 618, vol: 0.38, rate: 0.85 },
  { src: s("wrong"), from: 624, vol: 0.28, rate: 0.9 },
  { src: s("power-drill"), from: 690, vol: 0.3 },
  { src: s("power-drill"), from: 720, vol: 0.25 },
  { src: s("pipe-clank"), from: 812, vol: 0.32 },
  { src: s("pipe-clank"), from: 850, vol: 0.25, rate: 1.15 },
  { src: s("bubbles"), from: 872, dur: 40, vol: 0.45, fadeOut: 10 },
  { src: s("sparkle"), from: 892, vol: 0.35 },
  { src: s("pop2"), from: 925, vol: 0.55, rate: 0.9 },
  { src: s("drip"), from: 944, vol: 0.75 },
  { src: s("drip"), from: 968, vol: 0.75 },
  { src: s("pop5"), from: 978, vol: 0.3 },
  { src: s("pop5"), from: 984, vol: 0.3 },
  { src: s("pop5"), from: 990, vol: 0.3 },
  { src: s("pop5"), from: 996, vol: 0.3 },
  { src: s("wrong"), from: 1003, vol: 0.5 },
  { src: s("swoosh-air"), from: 1040, vol: 0.4, rate: 0.7 },
  { src: s("thud-slam"), from: 1049, vol: 0.75 },
  { src: s("sparkle-star"), from: 1053, vol: 0.4 },
  { src: s("pop2"), from: 1058, vol: 0.35 },
  { src: s("pop2"), from: 1064, vol: 0.35 },
  { src: s("splash-small"), from: 1236, vol: 0.25 },
  { src: s("tada"), from: 1262, vol: 0.45 },
  { src: s("party-horn"), from: 1264, vol: 0.32 },
  { src: s("splash-small"), from: 1272, vol: 0.4 },
  { src: s("splash-small"), from: 1287, vol: 0.38, rate: 1.1 },
  { src: s("splash-small"), from: 1302, vol: 0.36 },
  { src: s("sparkle-star"), from: 1332, vol: 0.45 },
  { src: s("sparkle"), from: 1392, vol: 0.4 },
  ...whooshCues,
];

// screen-space sparkle bursts: [frame, x, y, size]
export const SPARKLES: [number, number, number, number][] = [
  [455, 330, 1290, 90], [462, 470, 1360, 60], [470, 400, 1240, 70], [480, 300, 1380, 50],
  [885, 520, 1180, 80], [895, 600, 1240, 55], [903, 460, 1260, 60],
  [1051, 820, 1060, 110], [1056, 950, 1000, 70], [1062, 760, 1150, 60],
  [1238, 520, 880, 80], [1248, 640, 930, 60],
  [1266, 470, 690, 90], [1280, 330, 760, 60], [1295, 560, 640, 70],
  [1330, 560, 700, 90], [1342, 420, 780, 60], [1360, 700, 640, 70], [1390, 540, 1300, 90],
  [1402, 420, 1360, 60], [1415, 660, 1330, 70],
];

// confetti bursts: [frame, duration]
export const CONFETTI: [number, number][] = [
  [403, 46],
  [1262, 62],
];

// camera shake windows: [from, to, amplitude px]
export const SHAKE: [number, number, number][] = [
  [672, 809, 5],
  [1049, 1060, 16],
];

// speed-line bursts (emphasis): [from, to]
export const SPEEDLINES: [number, number][] = [
  [672, 690],
  [1034, 1052],
];
