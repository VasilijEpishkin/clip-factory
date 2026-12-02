"""Dub a narration onto an existing timeline: every phrase starts where the same phrase starts in the original voice,
and is slowed to RATE or sped up (ffmpeg atempo) only as much as it needs to end before the next one.
edge-tts is called at its default pace (ru-RU-DmitryNeural returned no audio at all on 01.12.2026, even plain).
VOICE=el:<voice_id> uses ElevenLabs eleven_multilingual_v2 with character timestamps (ELEVENLABS_API_KEY from .env).
usage: ~/.local/share/uv/tools/edge-tts/bin/python tts_fit.py beats.txt OUT_PREFIX TOTAL_S
beats.txt: one phrase per line, "start_seconds|text". env: VOICE (ru-RU-DmitryNeural), RATE (-6), GAP (0.15)."""
import asyncio, json, os, subprocess, sys, tempfile
import edge_tts

VOICE, BASE, GAP = os.environ.get("VOICE", "ru-RU-DmitryNeural"), int(os.environ.get("RATE", "-6")), float(os.environ.get("GAP", "0.15"))


def say_el(text, path, voice):
    import base64, urllib.request
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.2, "use_speaker_boost": True}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req))
    open(path, "wb").write(base64.b64decode(d["audio_base64"]))
    a, words, cur = d["alignment"], [], ""
    for c, st, en in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if c.isspace():
            if cur: words.append({"t": t0, "d": last - t0, "w": cur}); cur = ""
            continue
        if not cur: t0 = st
        cur += c; last = en
    if cur: words.append({"t": t0, "d": last - t0, "w": cur})
    return [dict(w, w=w["w"].strip('.,:;!?…"«»—')) for w in words if w["w"].strip('.,:;!?…"«»—')]


async def say(text, path):
    if VOICE.startswith("el:"): return say_el(text, path, VOICE[3:])
    words = []
    with open(path, "wb") as f:
        async for ch in edge_tts.Communicate(text, VOICE, boundary="WordBoundary").stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": words.append({"t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "w": ch["text"]})
    return words


async def main(beats_path, out, total):
    beats = [(float(a), b.strip()) for a, b in (l.split("|", 1) for l in open(beats_path, encoding="utf-8") if l.strip())]
    tmp, words, inputs, report = tempfile.mkdtemp(), [], [], []
    for i, (t0, text) in enumerate(beats):
        window = (beats[i + 1][0] if i + 1 < len(beats) else total) - t0 - GAP
        raw, path = f"{tmp}/{i}.mp3", f"{tmp}/{i}.wav"
        w = await say(text, raw)
        end = w[-1]["t"] + w[-1]["d"]
        tempo = min(1.35, max(1 + BASE / 100, end / window))  # base pace, faster only if the phrase overruns (cap: still natural)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", f"atempo={tempo:.4f}", path], check=True)
        report.append(f"{t0:6.2f}  window {window:5.2f}  speech {end / tempo:5.2f}  tempo x{tempo:.2f}{'  OVERRUN' if end / tempo > window + 0.01 else ''}  {text}")
        words += [{"t": round(t0 + x["t"] / tempo, 3), "d": round(x["d"] / tempo, 3), "w": x["w"]} for x in w]
        inputs.append((t0, path))
    args = sum((["-i", p] for _, p in inputs), [])
    mix = "".join(f"[{k}]adelay={int(t * 1000)}:all=1[a{k}];" for k, (t, _) in enumerate(inputs))
    mix += "".join(f"[a{k}]" for k in range(len(inputs))) + f"amix=inputs={len(inputs)}:normalize=0,apad,atrim=0:{total}[o]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args, "-filter_complex", mix, "-map", "[o]", "-ar", "24000", "-b:a", "96k", f"{out}.mp3"], check=True)
    json.dump(words, open(f"{out}.words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("\n".join(report))


asyncio.run(main(sys.argv[1], sys.argv[2], float(sys.argv[3])))
