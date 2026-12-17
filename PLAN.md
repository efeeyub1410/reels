# just.prompt_it — daily reel plan

Account: **just.prompt_it** on Instagram, TikTok and YouTube ("Just Prompt It").
Series format: Claude builds a real, working tool from one message; the reel shows the problem, the prompt, the code, and the tool working.

## Current series: "I built a barbershop's whole system with Claude" (8 days)

Each reel opens on a problem barbers know (pain first), then the one-message prompt, then the tool working. On-screen label: "Day X of 8".

| Day | Build | Hook (problem first) | Status |
|---|---|---|---|
| 0 | Series trailer: "8 things to build for your barbershop with Claude" (list format of reference #5) | "Barbers: I'm building 8 tools for your shop. One a day." | scheduled 2026-12-08 20:00 |
| 1 | Digital loyalty card (stamps, every 10th cut free, save to home screen) | "Barbers: your stamp card now lives on their phone." — real tap + stamp on frame 0, paper card rips at 3.5 s | posted 2026-12-09 20:00 |
| 2 | No-show fixer: booking page with reminder + confirm/cancel | "Barbers: your empty chair now refills itself." — real tool on frame 0: tap "Can't make it", 3:00 row goes red, waitlist refills it green by 2.4 s | posted 2026-12-10 20:00 |
| 3 | Weekly earnings tracker (tap a cut, cash/card/tips, real week by day) | "Barbers: what did you make this week?" — real tracker on frame 0, receipts sucked into it, tap → total races $1,205 → $1,240 and locks with COUNTED stamp at 1.2 s | posted 2026-12-11 20:00 |
| 4 | "What cut do I want?" style picker (fade, taper, crop…) | "This app shows you the haircut before you get it." — frame 0: mohawk already landed, old bowl cut flying out of the phone; 4 cuts swap, THAT ONE stamp by 2.0 s | posted 2026-12-16 23:12 |
| 5 | Price list on a QR code, with add-ons | "This button makes your barber stop talking." (see "Next reel, ready to voice") | todo |
| 6 | Walk-in queue screen ("You're #3, ~25 min") | "Walk-ins keep asking 'how long?'" | todo |
| 7 | Tip page on a QR code at the mirror | "Nobody carries cash anymore — so no tips." | todo |
| 8 | Review booster (5★ → Google, lower → private feedback) | "Happy customers never leave reviews." | todo |

After day 8: continue "You asked, Claude built it" with viewer ideas (comments with BUILD), or a new series.

## Ready, not posted
If a reel is listed here when a run starts, post it as that day's reel instead of building a new one, then move it to the posted log.
(nothing waiting)

## Next reel, ready to voice (Day 5)
Not made on 2026-12-17: ElevenLabs was out of credits (49 left, 278 needed; free plan, resets 2026-12-20). Nothing was posted that day. Check credits first, then build from this:
- **Build:** price list that opens from a QR code; tap a cut and add-ons, the total adds itself up. One add-on is "No small talk +$10".
- **Hook (picked from 3; the others were handwriting flying off a paper price list into an app, and a QR code bursting into a menu):** "This button makes your barber stop talking." For anyone who has sat in that chair, works on mute, and something to send a friend.
- **Frame 0:** big phone, cartoon barber mid-sentence with speech bubbles, finger already on "No small talk +$10", a zip already closing across his mouth. Bubbles burst, zip locks ~0.5 s, total races up $10, he puffs his cheeks trying to talk, SILENCE stamp lands on "stop talking".
- **Late second payoff (~9 s):** with each tap he talks more until bubbles cover the screen, then "No small talk" again and ALL sound cuts out for a beat. Loop: the zip bursts open into frame 0.
- **Liam, one take:** `[excited] This button makes your barber stop talking. [long pause] [casual] I typed one message. [long pause] [upbeat] Scan it. Pick your cut. See the bill. [long pause] [deadpan] And ten dollars buys silence. [long pause] [excited] Comment BUILD, and tell me what to make next.`
- **Prompt on screen:** "Make my barbershop price list an app that opens from a QR code. Add a button for no small talk."

## Posted log
- 2026-12-16 — Day 4 of 8: cut picker (tap a style, change colour, exact numbers for the barber) — format: single narrator (Liam) — 13.2 s — videos/2026-12-15-day4-cut-picker.mp4 — made 2026-12-15, posted with shareNow at 23:12 (not 20:00: Buffer was on the wrong account until late evening; keep the late slot in mind when reading the numbers) on IG, TikTok, YouTube. First reel in the NEW DIRECTION (payoff on frame 0, 13 s, hook for anyone). Code: pipeline/day4/ (one 3D HTML scene with the real tool in an iframe, 8-sample motion blur; serve build dir on :8765, then build.sh). Target: TikTok avg watch > 6 s, full-watch > 10%.
- 2026-12-11 — Day 3 of 8: weekly earnings tracker (tap a cut, cash/card/tips, real week vs. the $900 guess) — format: conversation (Liam barber ↔ George as Claude; problem → ask → built story, and Day 2 was narrator) — 24.5 s — videos/2026-12-11-day3-earnings-tracker.mp4 — scheduled 20:00 on IG, TikTok, YouTube. Hook: frame 0 = real tracker with receipts flying into it and a finger on "Skin fade $35"; tap 0.32 s, total races and locks at $1,240 by 1.15 s + COUNTED stamp; claim "what did you make this week?" by 1.8 s. Pain beat 2.6 s (receipt jar + "$900?" guess note), open loop paid off at 19 s (+$340 more than you guessed). Target: IG skip < 52% (Day 1 best), TikTok avg watch > 4.9 s.
- 2026-12-10 — Day 2 of 8: no-show fixer (reminder + confirm/cancel + waitlist refill) — format: single narrator (Liam; the last two posted reels were two-voice, and this story is a fast result → pain → fix run) — 23.5 s — videos/2026-12-10-day2-no-show-fixer.mp4 — scheduled 20:00 on IG, TikTok, YouTube. Hook: frame 0 = real tool, tap on "Can't make it" at 0.4 s, slot red at 0.6 s, refilled green at 2.4 s; pain beat cut to 3.5 s with a spinning empty chair, racing clock and NO-SHOW stamp. Target: beat Day 1 (IG skip 52%, TikTok avg watch 4.9 s) → IG skip <50%, TikTok avg >6 s.
- 2026-12-09 — Day 1 of 8: digital loyalty card — format: conversation (Liam barber ↔ George as Claude; problem → ask → built) — 24.6 s — videos/2026-12-09-day1-loyalty-card.mp4 — scheduled 20:00 on IG, TikTok, YouTube. Hook: frame 0 = real loyalty card with a tap stamping 7→8, claim lands 1.0–2.8 s, pain line after. Target: IG skip <60%, TikTok avg watch >8 s.
- 2026-12-08 — (extra, not a series day) "How Claude made the Moon what-if reel" tutorial — two voices (Liam + George) — videos/2026-12-08-how-claude-made-moon-reel.mp4 — scheduled for 2026-12-09 18:00 on IG, TikTok, YouTube. It does NOT count as the 2026-12-09 reel: Day 1 still gets made and posted at 20:00 that day.
- 2026-12-08 — Series trailer (8 tools, one a day) — format: single narrator (Liam) — videos/2026-12-08-series-trailer-v13.mp4 — scheduled 20:00 on IG, TikTok, YouTube.
- 2026-12-07 — Barber shop website (Blade & Brush) — videos/2026-12-07-barber-site.mp4 — posted IG, TikTok, YouTube.

## Performance log (Windsor.ai, read before writing the hook)
Numbers from the Windsor.ai connector (last refreshed 2026-12-17 18:30, about 19 h after Day 4 was posted). Each daily run adds yesterday's reel here before making a new one.
Windsor account IDs — just.prompt_it: Instagram `17841452924754364`, TikTok `_000ykVmV_-v3AoSZ6x4EYgc3AzhlQ89flVD`, YouTube `173915` (justpit123@gmail.com). (@whatif_daily3d: Instagram `17841450745713916`, TikTok `_000lbsYIZLocjQK6K0iZ8Ohb89a81BhvowH`, YouTube `173904` — not this account, ignore for just.prompt_it.)

| Posted | Reel | TikTok views / avg watch / full-watch | IG views / skip <3s / avg watch | Lesson |
|---|---|---|---|---|
| 2026-12-07 | Barber shop website (26.7 s) | 500 / 4.5 s / 0.4% | 159 / 76% / 5.3 s | Opened on text, not on the result. 3 in 4 swipe away before 3 s. |
| 2026-12-08 | Series trailer (23.4 s) | 477 / 2.4 s / 0.8% | 109 / 75% / 5.7 s | List/announcement hook held people least (2.4 s on TikTok); IG skip 75%. Don't open on a list. |
| 2026-12-09 18:00 | Moon reel tutorial, extra (52.9 s) | 475 / 4.9 s / 1.3% | 89 / 79% / 3.5 s | "How I made it" about AI/me: worst IG skip (79%) and shortest IG watch. Keep reels ~20 s and about the viewer's shop. |
| 2026-12-09 20:00 | Day 1 loyalty card (24.6 s) | 506 / 5.1 s / 3.3% | 126 / **52%** / **6.3 s** | Frame 0 = real tool + tap WORKS: IG skip fell from 75–79% to 52% (beat the 60% target), best IG watch time and best TikTok full-watch (3.1%). But TikTok avg watch stuck at 4.9 s: people leave right after the hook, when the reel slows into the 3.6 s paper-card pain beat. Keep the pain beat short and keep the tool on screen. |
| 2026-12-10 20:00 | Day 2 no-show fixer (23.5 s, narrator) | 480 / 4.4 s / 1.9% | 116 / 62% / **6.7 s** | Skip got WORSE than Day 1 (62% vs 52%) and TikTok avg fell to 4.4 s. Frame 0 was a dense list of small booking rows: the "event" (one row turning red) was too small to read in half a second. The shorter pain beat did help after 3 s (best IG watch time, 6.7 s). Lesson: frame 0 needs ONE big, instantly readable object + a big physical event (Day 1's single stamp card beat Day 2's list). |
| 2026-12-11 20:00 | Day 3 earnings tracker (24.5 s, conversation) | 440 / 3.0 s / 1.1% | 135 / 52% / **7.5 s** | Split result: best IG watch time so far (7.5 s) and IG skip tied with Day 1 (52%), but TikTok avg fell to 3.0 s. "Barbers: what did you make this week?" is a question to one trade, so TikTok's broad audience swiped. One big object on frame 0 works; the opener must be for anyone. |
| 2026-12-16 23:12 | Day 4 cut picker (13.2 s, narrator, NEW DIRECTION) | 170 / 2.3 s / 2.3% (only ~19 h old) | 131 / **51.8%** / 4.8 s | Best IG skip so far by a hair, but the lowest TikTok avg watch of all (2.3 s; target was 6 s). Likely reasons (not proven; the late slot and small sample also matter): the story was finished at 2.0 s ("THAT ONE" stamp) and the rest repeated the same trick. Lesson: payoff on frame 0 AND something still unresolved, with a second, different payoff late in the reel. |

**Update (2026-12-11):** Day 2 (narrator, dense list on frame 0) lost on the first 3 s: IG skip 62% vs Day 1's 52%. Both barber reels with a single big object on frame 0 (Day 1 card, Day 3 number) are the pattern to keep. Keep the short pain beat (it lifted IG watch to 6.7 s). Still unbeaten: IG skip 52% and TikTok avg watch 4.9 s.

**Update (2026-12-10):** the tool-first hook fixed the first 3 s on IG. The new weak spot is seconds 3–7 (TikTok avg watch 4.9 s on every barber reel). Next target: IG skip under 50% and TikTok average watch over 6 s.
- After the hook, go straight into a short, fast pain beat (≤ 2.5 s) that keeps moving, with an open loop ("watch the 3 o'clock") so the viewer waits for the payoff.
- Reel ~20–21 s.

**What this says (2026-12-09):** reach is fine (≈500 TikTok views each), the first 3 seconds are not. Target for the next reels: IG skip rate under 60% and TikTok average watch time over 8 s.
- Frame 0 = the finished tool already working (a tap and a result on screen), not a title card or a list.
- Spoken claim lands by 1.5 s; the barber's pain line comes *after* the result is visible, not before.
- Cut the reel to ~20 s unless every extra second shows something new.

## Quality bar (user's standing instruction: take the time, do not cut corners to save effort)

Every reel must match or beat the series trailer (`videos/2026-12-08-series-trailer-v13.mp4`, code in `pipeline/trailer/`) and follow STYLE_REFERENCES.md. Concretely:
- **Real, working tool**, recorded being used: scrolling + a visible tap (white finger cursor, red ripple) + the result appearing. Never a drawn mockup.
- **Cinematic motion**: clips whip in with motion blur and slight 3D tilt, slow push-in/drift, glare sweep, blur-fade exits. Letter-by-letter text reveals, self-drawing underline, word-by-word descriptions, sliding chips. A new visual every ~1.5 s.
- **Barber touches** where they fit (subtle pole glow, snipping scissors) for contrast — a little, not a lot.
- **Smooth everything**: ~0.2 s crossfade at every scene change, never an empty frame, never animate font size frame-by-frame.
- **Audio**: ElevenLabs (Liam / George); cut lines ~60 ms before the first word and check the energy onset so no syllable is clipped; music low and ducked.
- **Check like a viewer**: before posting, render contact sheets at 10–15 fps across the hook (0–3.5 s), every scene change and the ending, and look at them. Fix anything that jumps, overlaps, clips, or looks unfinished, and re-render. Repeat until clean. Spending more time or tokens on this is expected.

## The hook (first 3 seconds) — the most important part of every reel

### NEW DIRECTION (set by the user on 11 Dec 2026; overrides anything older in this file that disagrees)
Every reel so far got ~470 TikTok views and stalled because viewers leave after 2–5 s of a ~24 s video. From now on:
- **Frame 0 = the finished result, big and moving**: the phone screen with the tool already working and its payoff happening. No "Barbers:" opener, no title card, no list, no build-up before the payoff.
- **Short: 10–15 s total.** Hook result 0–2 s, one-line "I typed one message" + the prompt 2–5 s, quick proof 5–12 s, end on the CTA. Cut everything else.
- **Broad appeal**: frame the hook for anyone ("I made an app that ___ with one message" / "This app ___"). The barbershop stays in the visuals and caption. "Day X of 8" small, never in the hook.
- **Goal to beat**: TikTok average watch time above 6 s and full-watch rate above 10%.

Vibe: punchy, confident, a bit cheeky. Barber-shop problem first, then the fix lands fast. Same cream paper + hard-shadow sticker look as the example reels the user liked; something physical happens to an object on screen.

Before building anything, load the virality skill, write **3 hooks**, and keep only one that passes all 8 checks:
1. Frame 0 is already moving (no fade-in, no empty or black frame).
2. Frame 0 shows something the viewer instantly recognises (a stamp card, an empty barber chair, a phone, a price board), not abstract art.
3. The main object fills ≥ 40% of the frame and moves from frame 1.
4. Something extraordinary happens before 3 s: it tears, shatters, burns, flips, stamps, a number races and locks.
5. The claim lands at ~1.2–1.6 s, word by word, big and high contrast.
6. The first spoken word is within 0.5 s and is the subject ("Barbers:"), not filler.
7. It works on mute.
8. It is about the viewer's shop/customers ("your customers", "your chair"), not about AI or me.

Then render stills at 0.0 s, 0.5 s, 1.2 s, 2.0 s and 3.0 s and look at them. If 0.0 s and 0.5 s look nearly the same, or the claim is hard to read, fix it before rendering the rest.

Hook storyboards for the series (starting points; improve if a stronger idea comes up):
| Day | 0.0 s | ~1.2 s event | Claim (VO + words) |
|---|---|---|---|
| 1 | A paper stamp card with 7/10 stamps fills the frame, wobbling | It rips in half; the phone loyalty card slams in with the 8th stamp thudding on | "Barbers: your customers lose your paper stamp cards." |
| 2 | Empty barber chair spinning slowly, clock ticking fast | A red "NO-SHOW" stamp slams onto the frame | "Empty chair. Again. They didn't show up." |
| 3 | A pile of crumpled receipts and a calculator flashing ERROR | Receipts fly into a clean weekly chart, total locks | "Barbers: do you actually know what you made this week?" |
| 4 | Customer photo with 5 hairstyle labels flashing over the head | Labels collapse into one "SKIN FADE ✓" chip | "Your clients can never explain the cut they want." |
| 5 | A blurry, crooked price photo taped to a wall | It peels off and falls; a crisp QR menu flips in | "Your price list is a blurry photo on the wall." |
| 6 | A crowd of "how long?" speech bubbles popping in | A big "#3 · 25 MIN" counter races and locks | "Walk-ins keep asking you: how long?" |
| 7 | An empty tip jar, a coin spinning and falling over | A QR tip card stamps onto the mirror, tip counter jumps | "Nobody carries cash anymore. So no tips." |
| 8 | Google rating stuck at 3 reviews, star blinking | Stars race up, the counter rolls 3 → 47 (shown as a demo, not a real shop's numbers) | "Your happy customers never leave reviews." |

## Rules
- **One reel per day.** If the posted log already has an entry for today's date, do not make another reel that day.
- Post time: **20:00 Europe/Sofia** daily (Europe evening peak, US lunchtime). Build starts ~18:30.
- **No AI-generated label** on any platform (user's choice).
- Voice: **ElevenLabs** — Liam (`TX3LPaxmHKxFdv7VOQHJ`) is the main voice, George (`JBFqnCBsd6RMkjVDRZzb`) plays Claude, model eleven_v4, one take per voice. **Each reel, decide** whether it works better as a conversation (barber ↔ Claude) or a single narrator (Liam), using the rules in pipeline/README.md step 3; never the same format 3 reels in a row. Record the format in the posted log. No "uh".
- Style: cream paper + dot grid, black-outlined cards with hard shadows, word-by-word captions top-left with one red italic serif accent word, mono labels top, tag chips row, stamps/chips popping in (pipeline/compose.py).
- Fully made by Claude: no footage from the user.
- Use fictional shop names (e.g. "Blade & Brush"); never a real business. No fake reviews or testimonials presented as real.
- End card: "Comment BUILD + what I should build. Tomorrow's reel is your comment." (in the series: tease tomorrow's day).
- Keep text out of the bottom ~20% of the frame (app UI).
