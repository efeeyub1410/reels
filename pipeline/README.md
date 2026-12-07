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
3. **Voiceover**: edit the 4 lines in `vo.py` (s1 hook, s2 prompt/code, s3 the tool working, s4 CTA) and run `python3 vo.py am_michael 1.15 <workdir>/vo`. Note each line's length.
4. **Compose**: copy `compose.py`, change the captions, PROMPT, labels, TAGS, chips/stamps, and set `SCENES` durations so each scene is ≥ its VO line + 0.3 s. Draw stills first (`python3 compose.py <workdir> still:s1:0.1 still:s3:5`) and look at them; then render (`python3 compose.py <workdir>`).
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
