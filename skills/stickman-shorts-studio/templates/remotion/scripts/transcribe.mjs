// VO -> word timestamps with whisper.cpp (downloaded once into ./whisper.cpp).
//   node scripts/transcribe.mjs            -> public/captions-raw.json
// env: FFMPEG (path to ffmpeg, default "ffmpeg" on PATH), WHISPER_MODEL (default "small"), WHISPER_LANG (default "id")
import path from "path";
import fs from "fs";
import { execFileSync } from "child_process";
import { downloadWhisperModel, installWhisperCpp, transcribe, toCaptions } from "@remotion/install-whisper-cpp";

const FFMPEG = process.env.FFMPEG || "ffmpeg";
const MODEL = process.env.WHISPER_MODEL || "small";
const LANG = process.env.WHISPER_LANG || "id";
const VERSION = "1.5.5";
const root = process.cwd();
const to = path.join(root, "whisper.cpp");
const src = path.join(root, "public", "audio", "vo.mp3");
const wav = path.join(to, "vo16k.wav");

if (!fs.existsSync(src)) throw new Error(`VO not found: ${src}`);
await installWhisperCpp({ to, version: VERSION });
await downloadWhisperModel({ model: MODEL, folder: to });
execFileSync(FFMPEG, ["-y", "-loglevel", "error", "-i", src, "-ar", "16000", "-ac", "1", wav]);

const out = await transcribe({
  model: MODEL,
  whisperPath: to,
  whisperCppVersion: VERSION,
  inputPath: wav,
  tokenLevelTimestamps: true,
  language: LANG,
});
const { captions } = toCaptions({ whisperCppOutput: out });
fs.writeFileSync(path.join(root, "public", "captions-raw.json"), JSON.stringify(captions, null, 2));
console.log(captions.map((c) => `${(c.startMs / 1000).toFixed(2)}-${(c.endMs / 1000).toFixed(2)} ${c.text}`).join("\n"));
