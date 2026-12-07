# just.prompt_it — daily reel plan

Account: **just.prompt_it** on Instagram, TikTok and YouTube ("Just Prompt It").
Series format: Claude builds a real, working tool from one message; the reel shows the problem, the prompt, the code, and the tool working.

## Current series: "I built a barbershop's whole system with Claude" (8 days)

Each reel opens on a problem barbers know (pain first), then the one-message prompt, then the tool working. On-screen label: "Day X of 8".

| Day | Build | Hook (problem first) | Status |
|---|---|---|---|
| 1 | Digital loyalty card (stamps, every 10th cut free, save to home screen) | "Barbers: your customers lose your paper stamp cards." — a paper card tears on frame 0 | todo |
| 2 | No-show fixer: booking page with reminder + confirm/cancel | "Empty chair. Again. They didn't show up." | todo |
| 3 | "What cut do I want?" style picker (fade, taper, crop…) | "Clients can never explain what cut they want." | todo |
| 4 | Price list on a QR code, with add-ons | "Your price list is a blurry photo on the wall." | todo |
| 5 | Walk-in queue screen ("You're #3, ~25 min") | "Walk-ins keep asking 'how long?'" | todo |
| 6 | Tip page on a QR code at the mirror | "Nobody carries cash anymore — so no tips." | todo |
| 7 | Review booster (5★ → Google, lower → private feedback) | "Happy customers never leave reviews." | todo |
| 8 | Weekly earnings tracker for barbers | "Barbers: do you actually know what you made this week?" | todo |

After day 8: continue "You asked, Claude built it" with viewer ideas (comments with BUILD), or a new series.

## Posted log
- 2026-12-07 — Barber shop website (Blade & Brush) — videos/2026-12-07-barber-site.mp4 — posted IG, TikTok, YouTube.

## Rules
- Post time: **20:00 Europe/Sofia** daily (Europe evening peak, US lunchtime). Build starts ~18:30.
- **No AI-generated label** on any platform (user's choice).
- Voice: Kokoro TTS `am_michael`, speed 1.15; music ducked under the voice (pipeline/mix.py).
- Style: cream paper + dot grid, black-outlined cards with hard shadows, word-by-word captions top-left with one red italic serif accent word, mono labels top, tag chips row, stamps/chips popping in (pipeline/compose.py).
- Fully made by Claude: no footage from the user.
- Use fictional shop names (e.g. "Blade & Brush"); never a real business. No fake reviews or testimonials presented as real.
- End card: "Comment BUILD + what I should build. Tomorrow's reel is your comment." (in the series: tease tomorrow's day).
- Keep text out of the bottom ~20% of the frame (app UI).
