# ElevenLabs TTS with character timestamps -> mp3 + words.json (same format as edge-tts words.json)
import base64, json, os, sys, urllib.request
key = os.environ["ELEVENLABS_API_KEY"]; voice, text_file, out = sys.argv[1], sys.argv[2], sys.argv[3]
model = sys.argv[4] if len(sys.argv) > 4 else "eleven_multilingual_v2"
text = open(text_file).read().strip()
body = json.dumps({"text": text, "model_id": model, "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True}}).encode()
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                             data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req))
open(out + ".mp3", "wb").write(base64.b64decode(d["audio_base64"]))
a = d["alignment"]; chars, st, en = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
words, cur, t0 = [], "", None
for c, s, e in zip(chars, st, en):
    if c.isspace():
        if cur: words.append({"t": t0, "d": round(last - t0, 3), "w": cur}); cur = ""
        continue
    if not cur: t0 = s
    cur += c; last = e
if cur: words.append({"t": t0, "d": round(last - t0, 3), "w": cur})
for w in words: w["w"] = w["w"].strip('.,:;!?…"')
json.dump(words, open(out + ".words.json", "w"))
print(out, len(words), "words, ends", words[-1]["t"])
