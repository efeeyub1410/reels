import sys, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k = Kokoro('/home/claude/tts/kokoro.onnx', '/home/claude/tts/voices.bin')
voice, speed, outdir = sys.argv[1], float(sys.argv[2]), sys.argv[3]
LANG = 'en-gb' if voice.startswith('b') else 'en-us'
LINES = {
 's1': "I asked Claude for a barber shop website. One message. And this came back.",
 's2': "This is the whole message. No templates, no code from me. Claude wrote every line by itself.",
 's3': "Real services and prices. Online booking that actually works. Pick a cut, pick a day, pick a time. Booked. And I didn't write a single line.",
 's4': "Your idea is next. Comment build, plus what I should build. Tomorrow's reel is your comment.",
}
for name, text in LINES.items():
    a, sr = k.create(text, voice=voice, speed=speed, lang=LANG)
    sf.write(f'{outdir}/{name}.wav', a, sr); print(name, round(len(a)/sr, 2))
