// Timeline data for one short. This is the only file that changes per video.
// Frames at 30 fps. SHOTS must match SH in produksi/<slug>/blender/build.py.
export const FPS = 30;
export const DURATION = 240; // total frames = ceil(VO seconds * 30) + a short tail

// media in public/
export const VIDEO_SRC = "render/video.mp4"; // Blender frames encoded with ffmpeg (yuv420p)
export const VO_SRC: string | null = "audio/vo.mp3";
export const MUSIC_SRC: string | null = "audio/music.mp3";
export const MUSIC_VOL = 0.11; // under the voice
export const MUSIC_TAIL_VOL = 0.22; // after the last word
export const VO_END = 210; // frame where the VO ends (music rises after it)

// caption look: up to `words` words together, at 67-70 % of the height, thin stroke so the picture stays the star
export const CAPTION = { top: 1300, size: 84, stroke: 11, words: 3, maxChars: 15, color: "#FFFFFF", keyColor: "#FFD84A" };

export const SHOTS: Record<string, [number, number]> = {
  S01: [0, 160], // one long take: front -> low side -> behind the pack
  S02: [160, 240],
};

// mist = fog dissolve, the default between places or times (colour optional: white mist, "#2A211C" smoke, "#D9B98A" dust)
// none = the render hides the join itself (whip inside a take, object passing the lens)
// zoom / whipL / whipR = fast beats, at most 1 in 4 cuts; flash = happy moment; dip = dark turn ("Tapi, ...")
export type TransitionKind = "mist" | "none" | "zoom" | "whipL" | "whipR" | "flash" | "dip";
export const CUTS: { at: number; kind: TransitionKind; color?: string }[] = [{ at: 160, kind: "mist", color: "#D3DEE8" }];

// words (lowercase, no punctuation) drawn in the key colour: at most one per sentence
export const KEYWORDS = new Set(["jernih", "caption"]);

export type Cue = {
  src: string;
  from: number; // frame
  dur?: number; // frames (default: up to 6 s or until the end)
  vol: number;
  trim?: number; // seconds to skip at the start of the file
  fadeIn?: number; // frames
  fadeOut?: number; // frames
  loop?: boolean;
  rate?: number;
};

const s = (f: string) => `audio/sfx/${f}.mp3`;

// cut sounds: soft airy whoosh under mist, deep one on flashes, silence on none / dip
const WHOOSH = ["whoosh-a", "whoosh-b"];
const whooshCues: Cue[] = CUTS.flatMap((c, i): Cue[] => {
  if (c.kind === "none" || c.kind === "dip") return [];
  if (c.kind === "flash") return [{ src: s("deep-whoosh"), from: Math.max(0, c.at - 8), dur: 40, vol: 0.35, fadeOut: 6 }];
  if (c.kind === "mist") return [{ src: s("deep-whoosh"), from: Math.max(0, c.at - 14), dur: 40, vol: 0.16, rate: 0.8, fadeIn: 6, fadeOut: 14 }];
  return [{ src: s(WHOOSH[i % 2]), from: Math.max(0, c.at - 5), dur: 18, vol: c.kind === "zoom" ? 0.14 : 0.24, fadeOut: 6 }];
});

export const CUES: Cue[] = [
  // --- beds / ambiences (one per location)
  { src: s("birds"), from: 0, dur: 160, vol: 0.16, fadeIn: 10, fadeOut: 20, loop: true },
  { src: s("campfire"), from: 150, dur: 90, vol: 0.3, fadeIn: 12, fadeOut: 12, loop: true },
  // --- one shots: every visible action gets a sound, also the whips inside a long take
  { src: s("whoosh-a"), from: 41, dur: 18, vol: 0.24, fadeOut: 6 },
  { src: s("whoosh-b"), from: 93, dur: 18, vol: 0.24, fadeOut: 6 },
  ...whooshCues,
];

// pill labels on the picture. point = the thing it names (a line is drawn to it)
export const LABELS: { from: number; to: number; x: number; y: number; text: string; point?: [number, number]; color?: string }[] = [
  { from: 118, to: 152, x: 850, y: 420, text: "AIR 2 LITER", point: [778, 650], color: "#3FA9F5" },
  { from: 124, to: 152, x: 210, y: 560, text: "P3K", point: [500, 690], color: "#FF6A5E" },
  { from: 130, to: 152, x: 300, y: 1060, text: "SLEEPING BAG", point: [560, 905], color: "#B58CFF" },
];

// progress panel at the top (route, budget, time, level). profile / marks / progress use 0..1; null = off
export const HUD: {
  from: number;
  to: number;
  profile: [number, number][];
  marks: [number, string][];
  progress: [number, number][]; // [frame, 0..1]
} | null = {
  from: 0,
  to: 100,
  profile: [[0, 0.05], [0.2, 0.3], [0.35, 0.22], [0.6, 0.62], [0.72, 0.5], [1, 1]],
  marks: [[0.2, "POS 1"], [0.6, "POS 2"], [1, "PUNCAK"]],
  progress: [[0, 0.02], [90, 0.2]],
};

// big numbered step badge: [from, to, number, label]
export const BADGES: [number, number, string, string][] = [];
// red cross drawn over a wrong choice: [from, to, x, y, size]
export const CROSSES: [number, number, number, number, number][] = [];
// floating question marks: [from, to, x, y, size]
export const QUESTIONS: [number, number, number, number, number][] = [];
// camera-shutter flashes: frames
export const SHUTTERS: number[] = [];

// screen-space sparkle bursts: [frame, x, y, size]
export const SPARKLES: [number, number, number, number][] = [];

// confetti bursts: [frame, duration]
export const CONFETTI: [number, number][] = [];

// camera shake windows: [from, to, amplitude px]  (machines ~5, impacts ~16)
export const SHAKE: [number, number, number][] = [];

// speed-line bursts (emphasis): [from, to]
export const SPEEDLINES: [number, number][] = [];
