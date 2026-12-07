# Reel pipeline

Everything runs in the Claude workspace. Output: 1080x1920, 30 fps, ~27 s mp4 with voiceover.

## One-time setup per session
```
pip install --break-system-packages -q kokoro-onnx soundfile scipy playwright
mkdir -p /home/claude/tts && cd /home/claude/tts
curl -sL -o kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -sL -o voices.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Fonts used: Inter Display (Bold/Black), Lora Italic, DejaVu Sans Mono (already installed in the workspace).

## Steps for a new reel (work dir e.g. /home/claude/build/<slug>)
1. **Build the tool** as one self-contained `site/index.html` (vanilla HTML/CSS/JS), designed to look great at 960x860. See `example_site/` for the quality bar. Use `.rise` entrance animations so the hook's first frame already moves.
2. **Record it**: adapt `record_site.py` — scroll keyframes (`keys`) and click events (`events`, matched by element text) for `hook` (120 frames) and `play` (300 frames). Animations are driven frame-by-frame with the Web Animations API, so timing is deterministic.
3. **Voiceover — ElevenLabs** (the user loves these voices; never fall back to Kokoro — if ElevenLabs is unreachable, stop and say so).
   - **Decide the format per reel, and write down why in one line:**
     - **Conversation** (barber talks to Claude, Claude answers) when the story is "I have a problem → I ask → it gets built": a back-and-forth makes the build feel real and lets the viewer's doubts be voiced ("Wait, like an actual app?").
     - **Single narrator** (Liam alone) when the reel is a fast list, a trailer/announcement, a numbers reveal, a montage, or the pace needs one voice driving it.
     - Mix it up: never the same format 3 reels in a row. Check the posted log (it records the format) before choosing.
   - Either way: short lines, natural pauses, emotion tags. No filler words like "uh"/"um" (the user hates them).
   - Voices (ElevenLabs, model `eleven_v4`): barber = **Liam** `TX3LPaxmHKxFdv7VOQHJ`; Claude = **George** `JBFqnCBsd6RMkjVDRZzb`.
   - For a conversation, write the script as alternating lines and make ONE `creative_generate_speech` call per voice (for a single narrator, one call for Liam) with `generations_count: 1` (never retry a call — it charges again), putting all of that voice's lines in order separated by `[long pause]`, each line starting with an emotion tag, e.g. `[frustrated] Claude, my customers keep losing my paper stamp cards. [long pause] [surprised] Wait... like an actual app?`. Create a flow first with `creative_create_flow` and pass its flow_id to both calls.
   - Wait ~20 s, then call `creative_get_flow_run_status` once per call to get `media[].url` and the per-word timestamps (`words[]`). Download each mp3 with curl (elevenlabsusercontent.com is on the allow-list).
   - Cut each line out using the word timestamps (from the first word after a tag to the last word before the next `[long pause]`), then lay the lines out alternating barber/Claude with ~0.2–0.35 s gaps. The first barber line starts at 0.05 s so the first word lands within 0.5 s.
   - When cutting lines by word timestamps, start each cut ~60 ms BEFORE the first word (timestamps can run late; cutting exactly on them clips the first syllable, e.g. "Comment" → "omment"). Listen-check by measuring the energy onset.
   - On screen: barber lines appear as "you" chat bubbles (cream, bottom-left), Claude lines type into a Claude box; keep captions word-synced using the timestamps.
   - Mix: music bed at ~0.5 under the voices (duck while anyone talks), light whooshes on cuts, loudness ~-15 LUFS.
4. **Compose**: copy `compose.py`, change the captions, PROMPT, labels, TAGS, chips/stamps, and set `SCENES` durations so each scene is ≥ its VO line + 0.3 s. Draw stills first (`python3 compose.py <workdir> still:s1:0.1 still:s3:5`) and look at them; then render (`python3 compose.py <workdir>`).
4b. **Transitions**: never hard-cut to an empty frame. Crossfade ~0.2 s at every scene change (blend the last frame of the old scene with the new one), and slide/fade text in at a fixed font size — never animate font size frame by frame (it jitters).
4c. **Cinematic look** (user feedback): show the REAL tool you built, never drawn mockups, and show it being USED: record it with scrolling and a visible tap (a round finger cursor gliding in, pressing, with a red ripple) and the result appearing — see pipeline/trailer/index.html `frameAt()` for the technique. Then make the clip move: whip in with motion blur and a slight 3D tilt, then a slow push-in and pan inside the frame with a soft glare sweep; exit with a blur-fade. Text reveals letter by letter rising from a mask with blur-to-sharp, an underline that draws itself, words fading up one by one. See the trailer script in the posted log's reel for reference.
5. **Mix**: set `starts` in `mix.py` to the scene start times (+0.15 s), run it, then concat scenes + `vo/mix.wav` with ffmpeg (`-c:v copy`).
6. **Publish**: copy the mp4 to `videos/YYYY-MM-DD-<slug>.mp4`, commit, push to `main`. Public URL:
   `https://raw.githubusercontent.com/efeeyub1410/reels/main/videos/<file>.mp4`
7. **Post with Buffer** (org "My organization", `6b1677f279561392f423a5eb`):
   - Instagram `6b168e195ead0a865d42e9b7`: metadata.instagram `{type: reel, shouldShareToFeed: true}`
   - TikTok `6b168bd65ead0a865d42d6e7`
   - YouTube `6b1688cc5ead0a865d42bc3f`: metadata.youtube `{type: short, title, categoryId: "28", madeForKids: false, privacy: public}`
   - `schedulingType: automatic`, `mode: customScheduled`, `dueAt` = today 20:00 Europe/Sofia (or `shareNow` if already past 20:00).
   - Never set `isAiGenerated` to true.
8. Update `PLAN.md` (status + posted log) and push.
