// Merge whisper sub-word tokens into words, then align them to the exact script text (correct spelling/punctuation).
//   node scripts/words.mjs   (reads public/captions-raw.json + naskah.txt -> public/captions.json)
import fs from "fs";
import path from "path";

const root = process.cwd();
const raw = JSON.parse(fs.readFileSync(path.join(root, "public", "captions-raw.json"), "utf8"));

// The exact script lives in naskah.txt (project root): spelling and punctuation come from it.
const SCRIPT = fs.readFileSync(path.join(root, "naskah.txt"), "utf8").trim();

// 1. merge tokens -> spoken words
const spoken = [];
for (const c of raw) {
  const t = c.text;
  if (!t.trim()) continue;
  const isPunct = /^[\s]*[.,!?;:]+$/.test(t);
  if (t.startsWith(" ") && !isPunct) {
    spoken.push({ w: t.trim(), s: c.startMs, e: c.endMs });
  } else if (spoken.length) {
    const last = spoken[spoken.length - 1];
    last.w += t.trim();
    last.e = Math.max(last.e, c.endMs);
  } else {
    spoken.push({ w: t.trim(), s: c.startMs, e: c.endMs });
  }
}

// 2. script words
const scriptWords = SCRIPT.split(/\s+/).filter(Boolean);
const norm = (x) => x.toLowerCase().replace(/[^a-z0-9]/g, "");

// 3. DP alignment (Levenshtein on word level with fuzzy match cost)
const lev = (a, b) => {
  const dp = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) dp[0][j] = j;
  for (let i = 1; i <= a.length; i++)
    for (let j = 1; j <= b.length; j++)
      dp[i][j] = Math.min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
  return dp[a.length][b.length];
};
const cost = (a, b) => {
  const x = norm(a), y = norm(b);
  if (!x || !y) return 1;
  return lev(x, y) / Math.max(x.length, y.length);
};
const n = scriptWords.length, m = spoken.length;
const D = Array.from({ length: n + 1 }, () => Array(m + 1).fill(Infinity));
const B = Array.from({ length: n + 1 }, () => Array(m + 1).fill(null));
D[0][0] = 0;
for (let i = 0; i <= n; i++)
  for (let j = 0; j <= m; j++) {
    if (i < n && j < m) {
      const c = D[i][j] + cost(scriptWords[i], spoken[j].w);
      if (c < D[i + 1][j + 1]) { D[i + 1][j + 1] = c; B[i + 1][j + 1] = "m"; }
    }
    if (i < n && D[i][j] + 0.9 < D[i + 1][j]) { D[i + 1][j] = D[i][j] + 0.9; B[i + 1][j] = "s"; } // script word not heard
    if (j < m && D[i][j] + 0.9 < D[i][j + 1]) { D[i][j + 1] = D[i][j] + 0.9; B[i][j + 1] = "h"; } // extra heard word
  }
const map = Array(n).fill(null);
const extraByScript = {};
let i = n, j = m;
while (i > 0 || j > 0) {
  const b = B[i][j];
  if (b === "m") { map[i - 1] = [j - 1]; i--; j--; }
  else if (b === "s") { i--; }
  else { // heard word without script word: attach its time to the previous script word
    (extraByScript[i - 1] ??= []).push(j - 1); j--;
  }
}
// 4. build final word timings
const words = scriptWords.map((w, k) => {
  const idx = [...(map[k] ?? []), ...(extraByScript[k] ?? [])];
  if (!idx.length) return { text: w, startMs: null, endMs: null };
  return { text: w, startMs: Math.min(...idx.map((q) => spoken[q].s)), endMs: Math.max(...idx.map((q) => spoken[q].e)) };
});
// fill gaps for unheard words by interpolation
for (let k = 0; k < words.length; k++) {
  if (words[k].startMs !== null) continue;
  let a = k - 1; while (a >= 0 && words[a].endMs === null) a--;
  let b = k + 1; while (b < words.length && words[b].startMs === null) b++;
  const s = a >= 0 ? words[a].endMs : 0, e = b < words.length ? words[b].startMs : s + 300;
  const cnt = b - a - 1, step = (e - s) / cnt;
  for (let q = a + 1; q < b; q++) { words[q].startMs = s + step * (q - a - 1); words[q].endMs = s + step * (q - a); }
}
const captions = words.map((w) => ({
  text: " " + w.text, startMs: Math.round(w.startMs), endMs: Math.round(w.endMs), timestampMs: null, confidence: null,
}));
fs.writeFileSync(path.join(root, "public", "captions.json"), JSON.stringify(captions, null, 2));
console.log("spoken", m, "script", n);
console.log(captions.map((c) => `${(c.startMs / 1000).toFixed(2)}-${(c.endMs / 1000).toFixed(2)}${c.text}`).join("\n"));
