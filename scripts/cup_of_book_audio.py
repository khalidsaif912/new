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
    args = ap.parse_args()

    images = Path(args.images_dir)
    audio = Path(args.audio_dir)
    audio.mkdir(parents=True, exist_ok=True)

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
    print(f"generated {done}, failed {failed}")
    return 1 if (failed and not done) else 0


if __name__ == "__main__":
    sys.exit(main())
