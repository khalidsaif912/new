#!/usr/bin/env python3
"""Generate MP3 narration for A Cup of Book article images with the Gemini API.

For every image in docs/a-cup-of-book/images/ that has no matching MP3 in
docs/a-cup-of-book/audio/, this script:
  1. reads the Arabic article text from the image (Gemini vision) and caches it
     as audio/<name>.txt,
  2. turns the text into speech (Gemini TTS, voice Kore),
  3. encodes it to MP3 with ffmpeg,
  4. rewrites audio/manifest.json so the page shows the player automatically.

Newest articles are processed first. If the free quota runs out (HTTP 429) the
script stops cleanly; the next scheduled run continues where it stopped.

Environment:
  GEMINI_API_KEY   required
  GEMINI_API_KEY_2 optional; used when the first key's daily quota is used up (also _3)
  TTS_VOICE        default "Kore"
  TTS_MODELS       comma separated model ids, tried in order
  VISION_MODELS    comma separated model ids, tried in order
"""
import argparse
import base64
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

DEFAULT_TTS_MODELS = [
    "gemini-3.8-flash-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-flash-preview-tts",
]
DEFAULT_VISION_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
]

EXTRACT_PROMPT = (
    "هذه صورة مقال عربي من سلسلة «فنجان من كتاب». اكتب النص الذي يُقرأ صوتياً لهذا المقال "
    "بالعربية الفصحى، بالترتيب التالي: عنوان المقال وحده في السطر الأول ثم سطر فارغ، ثم اسم الكتاب والمؤلف بصيغة جملة "
    "(من كتاب ... للمؤلف ...)، ثم نص المقال كاملاً كما هو دون تلخيص أو إضافة، بما في ذلك "
    "العناوين الفرعية المرقمة (اقرأ الرقم كلمة، مثل: أولاً، ثانياً). "
    "تجاهل الشعارات والترويسة والتذييل وتاريخ الإصدار وأي نص إنجليزي وأي نص داخل الصور. "
    "أعد النص فقط دون أي مقدمة أو تنسيق أو علامات."
)


SYNC_PROMPT = (
    "هذه صورة مقال عربي من سلسلة «فنجان من كتاب». أعد JSON فقط (بدون أي شرح أو تنسيق ماركداون): "
    "مصفوفة بأسطر نص المقال الفعلية كما تظهر في الصورة، بترتيب القراءة من الأعلى إلى الأسفل، "
    "تبدأ من سطر العنوان الرئيسي للمقال وتنتهي بآخر سطر من المقال. "
    "تجاهل الشعارات والترويسة والتذييل وتاريخ الإصدار وأي نص داخل الصور. "
    "لكل سطر مرئي كائن بالشكل: {\"text\": \"نص السطر\", \"box_2d\": [ymin, xmin, ymax, xmax]} "
    "حيث الإحداثيات مطبّعة من 0 إلى 1000 بالنسبة لأبعاد الصورة كاملة، والمستطيل يحيط بالسطر كله بإحكام."
)


class QuotaExceeded(Exception):
    pass


def post(model, body, key, timeout=300):
    req = urllib.request.Request(
        API.format(model=model),
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise ApiError(e.code, detail)


class ApiError(Exception):
    def __init__(self, code, detail):
        super().__init__(f"HTTP {code}: {detail}")
        self.code = code
        self.detail = detail


class KeyRing:
    """API keys tried in order; moves to the next one when the daily quota is gone."""

    def __init__(self, keys):
        self.keys = list(keys)
        self.i = 0

    def get(self):
        return self.keys[self.i]

    def rotate(self):
        if self.i + 1 < len(self.keys):
            self.i += 1
            print(f"  daily quota reached on key #{self.i}; switching to key #{self.i + 1}")
            return True
        return False


def call_models(models, bodies, key, label):
    """Try each model (and each body variant); stop on quota, skip unknown models.

    `key` is a KeyRing; on a daily quota error the next key is tried before giving up.
    """
    last = None
    for model in models:
        for body in bodies:
            for attempt in range(3):
                try:
                    return post(model, body, key.get())
                except ApiError as e:
                    last = e
                    if e.code == 429:
                        # Per-minute limits clear in seconds; daily limits do not.
                        if attempt < 2 and "per minute" in e.detail.lower():
                            time.sleep(30)
                            continue
                        if key.rotate():
                            return call_models(models, bodies, key, label)
                        raise QuotaExceeded(str(e))
                    if e.code in (500, 503) and attempt < 2:
                        time.sleep(5 * (attempt + 1))
                        continue
                    print(f"  [{label}] {model}: {e}", file=sys.stderr)
                    break  # try next body variant / model
    raise RuntimeError(f"{label}: all models failed; last error: {last}")


def extract_text(image_path, models, key):
    data = base64.b64encode(image_path.read_bytes()).decode()
    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    body = {
        "contents": [{"parts": [
            {"text": EXTRACT_PROMPT},
            {"inline_data": {"mime_type": mime, "data": data}},
        ]}],
        "generationConfig": {"temperature": 0},
    }
    resp = call_models(models, [body], key, "vision")
    parts = resp["candidates"][0]["content"]["parts"]
    text = "".join(p.get("text", "") for p in parts).strip()
    if len(text) < 200:
        raise RuntimeError(f"extracted text too short ({len(text)} chars)")
    return text


def extract_lines(image_path, models, key):
    """Ask Gemini vision for each visible text line with its bounding box (0-1000)."""
    data = base64.b64encode(image_path.read_bytes()).decode()
    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    body = {
        "contents": [{"parts": [
            {"text": SYNC_PROMPT},
            {"inline_data": {"mime_type": mime, "data": data}},
        ]}],
        "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
    }
    body["generationConfig"]["responseSchema"] = {
        "type": "ARRAY",
        "items": {
            "type": "OBJECT",
            "properties": {
                "text": {"type": "STRING"},
                "box_2d": {"type": "ARRAY", "items": {"type": "INTEGER"}},
            },
            "required": ["text", "box_2d"],
        },
    }
    items, last = None, None
    for model in models:  # a model can return broken JSON: try the next one
        try:
            resp = call_models([model], [body], key, "lines")
            parts = resp["candidates"][0]["content"]["parts"]
            raw = "".join(p.get("text", "") for p in parts).strip()
            raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
            try:
                items = json.loads(raw)
            except ValueError:
                items = [
                    {"text": m.group(1), "box_2d": [m.group(2), m.group(3), m.group(4), m.group(5)]}
                    for m in re.finditer(
                        r'"text"\s*:\s*"(.*?)"\s*,\s*"box_2d"\s*:\s*\[\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]',
                        raw, flags=re.S)
                ]
            if items and len(items) >= 5:
                break
            last = RuntimeError(f"{model}: unusable lines ({len(items or [])})")
        except QuotaExceeded:
            raise
        except Exception as e:
            last = e
            print(f"  [lines] {model}: {e}", file=sys.stderr)
    if not items:
        raise RuntimeError(f"lines: no model gave usable output; last error: {last}")
    lines = []
    for it in items:
        try:
            y0, x0, y1, x1 = [max(0, min(1000, float(v))) for v in it["box_2d"]]
            text = re.sub(r"\s+", " ", str(it["text"])).strip()
        except Exception:
            continue
        if text and y1 > y0 and x1 > x0:
            lines.append({"text": text, "box": [x0 / 1000, y0 / 1000, (x1 - x0) / 1000, (y1 - y0) / 1000]})
    lines.sort(key=lambda l: l["box"][1])
    if len(lines) < 5:
        raise RuntimeError(f"too few lines ({len(lines)})")
    return lines


_AR_MARKS = re.compile(r"[ً-ٰٟـ]")
_NOT_WORD = re.compile(r"[^\w]+", re.U)


def _norm_with_map(text):
    """Lower-noise form of `text` (no diacritics/punctuation, single spaces) + index map to the original."""
    out, idx, prev_space = [], [], True
    for i, ch in enumerate(text):
        if _AR_MARKS.match(ch):
            continue
        if _NOT_WORD.match(ch) or ch == "_":
            if not prev_space:
                out.append(" "); idx.append(i); prev_space = True
            continue
        ch = {"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"}.get(ch, ch)
        out.append(ch); idx.append(i); prev_space = False
    return "".join(out), idx


def _speech_positions(text):
    """Cumulative 'speech time' per character: 1 per char, plus pauses at sentence ends and paragraphs."""
    pos, acc = [], 0.0
    for i, ch in enumerate(text):
        pos.append(acc)
        acc += 1.0
        if ch in ".!؟?؛" or ch == "…":
            acc += 8
        elif ch == "،" or ch == ",":
            acc += 3
        elif ch == chr(10):
            acc += 10
    pos.append(acc)
    return pos


def build_sync(lines, narration=""):
    """Place each image line on the audio timeline by finding its words inside the narration text.

    Result is in fractions of the audio duration. Lines that cannot be found are interpolated
    between their found neighbours, so one OCR slip cannot throw the whole article off.
    """
    narration = narration.strip()
    if len(narration) < 50:  # no narration text: fall back to spreading by line length
        narration = chr(10).join(l["text"] for l in lines)
    norm, idx = _norm_with_map(narration)
    speech = _speech_positions(narration)
    total = speech[-1] or 1.0

    found, cursor = [], 0
    for l in lines:
        ln, _ = _norm_with_map(l["text"])
        hit = -1
        for n in (18, 12, 8):
            key = ln[:n].strip()
            if len(key) < 5:
                continue
            at = norm.find(key, cursor)
            if at != -1 and at - cursor < 1500:
                hit = at
                break
        if hit != -1:
            orig = idx[min(hit, len(idx) - 1)]
            found.append(speech[orig] / total)
            cursor = hit + 1
        else:
            found.append(None)

    # interpolate the gaps; guarantee monotonic order
    n = len(found)
    known = [i for i, v in enumerate(found) if v is not None]
    if not known:
        found = [i / n for i in range(n)]
    else:
        for i in range(n):
            if found[i] is None:
                lo = max((k for k in known if k < i), default=None)
                hi = min((k for k in known if k > i), default=None)
                if lo is None:
                    found[i] = max(0.0, found[hi] - 0.002 * (hi - i))
                elif hi is None:
                    found[i] = min(1.0, found[lo] + 0.002 * (i - lo))
                else:
                    found[i] = found[lo] + (found[hi] - found[lo]) * (i - lo) / (hi - lo)
    for i in range(1, n):
        found[i] = max(found[i], found[i - 1])
    out = []
    for i, l in enumerate(lines):
        f0 = found[i]
        f1 = found[i + 1] if i + 1 < n else 1.0
        if f1 <= f0:
            f1 = min(1.0, f0 + 0.004)
        out.append({"f0": round(f0, 4), "f1": round(f1, 4),
                    "box": [round(v, 4) for v in l["box"]], "t": l["text"][:24]})
    return {"version": 2, "intro": round(found[0], 4), "lines": out}


def detect_silences(mp3, ffmpeg):
    """Real timing of the MP3: (duration, speech_start, speech_end, [mid-times of internal pauses])."""
    r = subprocess.run([ffmpeg, "-hide_banner", "-i", str(mp3), "-af", "silencedetect=noise=-38dB:d=0.3",
                        "-f", "null", "-"], capture_output=True, text=True)
    err = r.stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    gaps, cur = [], None
    for ev in re.finditer(r"silence_(start|end): ([\d.]+)", err):
        v = float(ev.group(2))
        if ev.group(1) == "start":
            cur = v
        elif cur is not None:
            gaps.append((cur, v)); cur = None
    if cur is not None:
        gaps.append((cur, dur))
    lead, tail = 0.0, dur
    if gaps and gaps[0][0] < 0.25:
        lead = gaps[0][1]; gaps = gaps[1:]
    if gaps and gaps[-1][1] >= dur - 0.15:
        tail = gaps[-1][0]; gaps = gaps[:-1]
    return dur, lead, tail, [(a + b) / 2 for a, b in gaps]


def retime_sync(sync, narration, mp3, ffmpeg):
    """Replace the character-count timing estimate by real timing: pauses heard in the MP3 are matched to
    the punctuation of the narration, and each line is placed by interpolating between those anchors.
    Fixes the lens running ahead of (or behind) the voice. Needs sync version 2 (character-count timing)."""
    import bisect
    if sync.get("version", 2) >= 3 or not sync.get("lines"):
        return sync
    narration = narration.strip()
    if len(narration) < 50:
        return sync
    dur, lead, tail, sil = detect_silences(mp3, ffmpeg)
    if dur <= 0 or tail - lead < 5:
        return sync
    sp = _speech_positions(narration)
    total = sp[-1] or 1.0
    # character index of every line, recovered from its old fraction
    cidx = [min(len(narration), bisect.bisect_left(sp, l["f0"] * total)) for l in sync["lines"]]
    bnd = [i + 1 for i, ch in enumerate(narration) if ch in ".!؟?؛…،,\n" and i + 1 < len(narration)]

    def predict(anchors, pos):
        xs = [a[0] for a in anchors]; k = bisect.bisect_right(xs, pos)
        if k <= 0: return anchors[0][1]
        if k >= len(anchors): return anchors[-1][1]
        (x0, t0), (x1, t1) = anchors[k - 1], anchors[k]
        return t0 + (t1 - t0) * (pos - x0) / max(1e-9, x1 - x0)

    anchors = [(0.0, lead), (total, tail)]
    for _ in range(3):                                   # match pauses to punctuation, refine, repeat
        J, K, SKIP, MAXD = len(bnd), len(sil), 2.5, 7.0
        pt = [predict(anchors, sp[b]) for b in bnd]
        INF = 1e18
        D = [[INF] * (K + 1) for _ in range(J + 1)]; B = [[None] * (K + 1) for _ in range(J + 1)]
        D[0][0] = 0.0
        for j in range(J + 1):
            for k in range(K + 1):
                d = D[j][k]
                if d >= INF: continue
                if j < J and d + 0.3 < D[j + 1][k]: D[j + 1][k] = d + 0.3; B[j + 1][k] = (j, k, 0)   # boundary w/o pause
                if k < K and d + SKIP < D[j][k + 1]: D[j][k + 1] = d + SKIP; B[j][k + 1] = (j, k, 0)  # pause w/o boundary
                if j < J and k < K:
                    c = abs(pt[j] - sil[k])
                    if c < MAXD and d + c < D[j + 1][k + 1]: D[j + 1][k + 1] = d + c; B[j + 1][k + 1] = (j, k, 1)
        j, k, pairs = J, K, []
        while (j, k) != (0, 0) and B[j][k] is not None:
            pj, pk, hit = B[j][k]
            if hit: pairs.append((sp[bnd[pj]], sil[pk]))
            j, k = pj, pk
        pairs.reverse()
        a2 = [(0.0, lead)]
        for x, t in pairs:
            if x > a2[-1][0] and t > a2[-1][1] and t < tail: a2.append((x, t))
        a2.append((total, tail))
        anchors = a2
    ts = [predict(anchors, sp[c]) for c in cidx]
    out, n = [], len(sync["lines"])
    f = [min(1.0, max(0.0, t / dur)) for t in ts]
    for i in range(1, n): f[i] = max(f[i], f[i - 1])
    for i, l in enumerate(sync["lines"]):
        f1 = f[i + 1] if i + 1 < n else 1.0
        if f1 <= f[i]: f1 = min(1.0, f[i] + 0.004)
        out.append({**l, "f0": round(f[i], 4), "f1": round(f1, 4)})
    return {"version": 3, "intro": round(f[0], 4), "lines": out}


def make_sync(img, audio_dir, models, key):
    txt = audio_dir / f"{img.stem}.txt"
    narration = txt.read_text(encoding="utf-8") if txt.exists() else ""
    lines = extract_lines(img, models, key)
    sync = build_sync(lines, narration)
    try:
        sync = retime_sync(sync, narration, audio_dir / f"{img.stem}.mp3", find_ffmpeg())
    except BaseException as e:   # SystemExit when ffmpeg is missing: keep the estimate, retime later
        print(f"   retime skipped: {e}", file=sys.stderr)
    (audio_dir / f"{img.stem}.sync.json").write_text(
        json.dumps(sync, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(lines)


def retime_all(audio_dir):
    ff = find_ffmpeg(); n = 0
    for sj in sorted(audio_dir.glob("*.sync.json")):
        stem = sj.name[:-len(".sync.json")]
        mp3, txt = audio_dir / f"{stem}.mp3", audio_dir / f"{stem}.txt"
        if not (mp3.exists() and txt.exists()):
            continue
        old = json.loads(sj.read_text(encoding="utf-8"))
        new = retime_sync(old, txt.read_text(encoding="utf-8"), mp3, ff)
        if new is not old:
            sj.write_text(json.dumps(new, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            print(f"retimed {stem}"); n += 1
    return n


def pcm_to_wav(pcm, rate=24000, channels=1, bits=16):
    return (
        b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt "
        + struct.pack("<IHHIIHH", 16, 1, channels, rate, rate * channels * bits // 8,
                      channels * bits // 8, bits)
        + b"data" + struct.pack("<I", len(pcm)) + pcm
    )


def synthesize(text, models, voice, key):
    # Two request shapes: the long-standing one, then the newer one.
    classic = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    newer = {
        "contents": [{"role": "user", "parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"voice": voice}},
        },
    }
    resp = call_models(models, [classic, newer], key, "tts")
    part = resp["candidates"][0]["content"]["parts"][0]
    inline = part.get("inlineData") or part.get("inline_data")
    audio = base64.b64decode(inline["data"])
    if audio[:4] == b"RIFF":
        return audio
    mime = inline.get("mimeType") or inline.get("mime_type") or ""
    m = re.search(r"rate=(\d+)", mime)
    return pcm_to_wav(audio, int(m.group(1)) if m else 24000)


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise SystemExit("ffmpeg not found (apt install ffmpeg / pip install imageio-ffmpeg)")


def wav_to_mp3(wav_bytes, out_path, ffmpeg):
    tmp = out_path.with_suffix(".tmp.wav")
    tmp.write_bytes(wav_bytes)
    try:
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(tmp), "-ac", "1", "-b:a", "64k", str(out_path)],
            check=True,
        )
    finally:
        tmp.unlink(missing_ok=True)


def article_no(path):
    m = re.search(r"(\d+)", path.stem)
    return int(m.group(1)) if m else 0


def write_manifest(audio_dir):
    """audio/manifest.json = {"audio": [keys], "titles": {key: title}} for the page player."""
    path = audio_dir / "manifest.json"
    titles = {}
    if path.exists():
        try:
            titles = dict(json.loads(path.read_text(encoding="utf-8")).get("titles") or {})
        except Exception:
            titles = {}
    keys = sorted(p.stem for p in audio_dir.glob("*.mp3"))
    for k in keys:
        txt = audio_dir / f"{k}.txt"
        if k not in titles and txt.exists():
            first = txt.read_text(encoding="utf-8").strip().splitlines()[0].strip()
            if 3 <= len(first) <= 90:
                titles[k] = first
    titles = {k: v for k, v in titles.items() if k in keys}
    path.write_text(
        json.dumps({"audio": keys, "titles": titles}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images-dir", default="docs/a-cup-of-book/images")
    ap.add_argument("--audio-dir", default="docs/a-cup-of-book/audio")
    ap.add_argument("--max", type=int, default=3, help="max new articles per run")
    ap.add_argument("--manifest-only", action="store_true")
    ap.add_argument("--retime", action="store_true", help="re-time existing sync files against the real MP3 pauses (no API calls)")
    ap.add_argument("--sync-max", type=int, default=100,
                    help="max articles per run that get line positions for the reading lens")
    ap.add_argument("--sync-only", default="", help="only build lens data for this article key, e.g. cup_of_book_22")
    args = ap.parse_args()

    images = Path(args.images_dir)
    audio = Path(args.audio_dir)
    audio.mkdir(parents=True, exist_ok=True)

    if args.retime:
        print("retimed:", retime_all(audio))
        return 0

    if args.manifest_only:
        print("manifest:", write_manifest(audio))
        return 0

    keys = []
    for name in ("GEMINI_API_KEY", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"):
        v = os.environ.get(name, "").strip()
        if v and v not in keys:
            keys.append(v)
    if not keys:
        print("::error::GEMINI_API_KEY is not set", file=sys.stderr)
        return 1
    key = KeyRing(keys)
    print(f"{len(keys)} API key(s) configured")

    voice = os.environ.get("TTS_VOICE", "Kore")
    tts_models = [m.strip() for m in os.environ.get("TTS_MODELS", "").split(",") if m.strip()] or DEFAULT_TTS_MODELS
    vis_models = [m.strip() for m in os.environ.get("VISION_MODELS", "").split(",") if m.strip()] or DEFAULT_VISION_MODELS

    todo = sorted(
        (p for p in images.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")
         and not (audio / f"{p.stem}.mp3").exists()),
        key=article_no, reverse=True,
    )
    if args.sync_only:
        todo = []
    print(f"{len(todo)} article(s) without audio; processing up to {args.max}")
    ffmpeg = find_ffmpeg() if todo else None
    done = failed = 0
    try:
        for img in todo:
            if done >= args.max:
                break
            print(f"-> {img.name}")
            txt_path = audio / f"{img.stem}.txt"
            try:
                if txt_path.exists():
                    text = txt_path.read_text(encoding="utf-8").strip()
                else:
                    text = extract_text(img, vis_models, key)
                    txt_path.write_text(text + "\n", encoding="utf-8")
                wav = synthesize(text, tts_models, voice, key)
                wav_to_mp3(wav, audio / f"{img.stem}.mp3", ffmpeg)
                done += 1
                write_manifest(audio)
                print(f"   ok ({len(text)} chars)")
            except QuotaExceeded as e:
                print(f"Quota reached, will resume next run: {e}")
                break
            except Exception as e:  # keep going with the next article
                failed += 1
                print(f"   failed: {e}", file=sys.stderr)
                if failed >= 2:
                    break
    finally:
        print("manifest:", write_manifest(audio))
    # Reading lens: line boxes for articles that have audio but no <name>.sync.json yet.
    try:
        cands = sorted(
            (p for p in images.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")
             and (audio / f"{p.stem}.mp3").exists()
             and (not args.sync_only or p.stem == args.sync_only)
             and (args.sync_only or not (audio / f"{p.stem}.sync.json").exists())),
            key=article_no, reverse=True,
        )
        limit = 1 if args.sync_only else args.sync_max
        for img in cands[:limit]:
            print(f"-> lens data {img.name}")
            stop = False
            for attempt in (1, 2, 3):  # Gemini often answers 503 "overloaded" for a short while
                try:
                    n = make_sync(img, audio, vis_models, key)
                    print(f"   ok ({n} lines)")
                    break
                except QuotaExceeded as e:
                    print(f"Quota reached during lens data: {e}")
                    stop = True
                    break
                except Exception as e:
                    print(f"   lens data failed, attempt {attempt}/3 (audio unaffected): {e}", file=sys.stderr)
                    if attempt < 3:
                        time.sleep(30 * attempt)
            if stop:
                break
    except Exception as e:
        print(f"lens data skipped: {e}", file=sys.stderr)
    print(f"generated {done}, failed {failed}")
    return 1 if (failed and not done) else 0


if __name__ == "__main__":
    sys.exit(main())
