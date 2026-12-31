# Coastal Calm reel recipe

How every reel for @the_coastal_calm gets made. Updated 1 Jan 2027 with everything the user has taught us since October.
Where this file and an older reel disagree, this file wins.

## The standard: every reel must match midnight-rooftop and after-the-noise

Set by the user on 26 Dec 2026: "this is our standard moving forward, every reels we make should be this standard from now."
On 29 Dec they added a second benchmark, after-the-noise: "i liked this one too, add this to our standard level as well."
Before showing any reel, compare its frames side by side with `midnight-rooftop/midnight-rooftop.mp4` and `after-the-noise/after-the-noise.mp4`. If it looks less real or moves less smoothly, fix it first. Don't show it.

- Realistic light, glass, metal and water (Blender Cycles), with real depth of field and motion blur.
- The real house, modelled from its photos, plus the real photos.
- One continuous camera journey, where each scene flows into the next.
- One wow moment where an object physically becomes the next scene, with no cut (the sound wave flattens into the sea horizon).
- Plain words a guest would say, and sound on every visible event.
- Allow about 2 hours to build. If a deadline is too tight for that, tell the user instead of lowering the quality.

## The five rules that matter most

1. **Show first, never post unasked.** Render, show the user, wait for a clear yes and a time. Nothing goes into `posts.json` as "scheduled" before that.
2. **A new world every reel.** Never reuse an earlier reel's setting, 3D metaphor, beat sequence or camera style. Copying the machinery (timeline, seek, render) is fine; copying the look is not. The user notices ("looks the same, you created the same one last time").
3. **Premium and tactile, never toy-like.** Low-poly towns, blocky islands and game-like geometry read as cheap ("worst reel so far"). A bare, clean model reads as unfinished ("mid, I expected more"). Every 3D object needs real-world detail, materials and light from the first draft.
4. **Real photos are the hero.** Use the real rooms, front and terrace photos inside the 3D world: on cards, polaroids, labels, a particle cloud sampled from the facade, a final reveal. 3D motion is the wrapper, never a replacement for the real house.
5. **Rotate everything.** The hook formula, the opening word, the voice and the music style change every reel. Check the log below before choosing.

## Facts you may and may not say

- The Coastal Calm: No.15, St. Francis Assisi Street, White Town, Pondicherry. Rock Beach is a 1-minute walk.
- **No sea view.** Never show or imply one. "Near the beach" / "1 minute from Rock Beach" is fine.
- Floors (standard rates from the site, checked 16 Nov 2026; label them "standard rate"):
  - Garden Floor: ground, 1BHK, up to 3, ₹3,499. **No terrace.**
  - Verandah Floor: 1st, 2BHK, up to 4, ₹4,499.
  - Horizon Suite: 2nd, 2BHK, up to 4, ₹4,499. **The only bathtub in the house.**
  - Upper House (1st + 2nd): 4BHK, up to 8, private rooftop terrace, ₹9,499.
  - Whole house: 5BHK, up to 11, ₹12,000.
- The rooftop terrace comes with the upper floors. If a reel shows a cheap price next to the terrace, say so on screen and in the voice.
- Bathrooms are off the hallway. Don't invent amenities, reviews, numbers or promises. Small "colour" details (chai stalls, "everyone ends up there") count as inventions too.
- Reviews: only real Google reviews (5.0 from 17 as shown on the site). Skip any review line that mentions a beach view.
- No guest names or faces without asking. Disclose AI footage in the caption (user's choice for the handshake clip).
- Every reel ends with one ask, thecoastalcalm.com (or thecoastalcalm.homes for owner reels) and +91 88704 67560.
- Owner reels (Coastal Calm Homes): open on the owner's loss in concrete words (rupees, damp, a locked empty house), keep a recognisable house on screen, keep The Coastal Calm itself mostly off screen.

## Looks that worked, and looks that failed

Liked or approved:
- **homes-3d** (28 Oct): full 3D house building with camera moves, Michael voice, loss hook. Best owner reel (~620 views).
- **guests-book** (13 Nov): 3D pop-up guest book on a wooden table, real photos as standing polaroids, real reviews.
- **slow-morning-v2** (14 Nov): sunrise flat-lay on linen, instant camera printing real photos, steel tumbler and dabarah.
- **earth-zoom** (17 Nov): real satellite flight from space to the street, pin, route to Rock Beach, real rooftop photo.
- **floor-select** (27 Nov): original open-world game look (sunset neon, palms, objective box, minimap, unlock). Inspired by GTA but with no Rockstar logos, fonts or catchphrases.
- **sand-house** (7 Dec): 64k glowing particles, sand to the real facade to the name to the price, bloom, burst to the real terrace.
- **exploded-floors v2** (10 Dec): rich house model in sunset light, floors lifting apart with label lines to real photos.

- **string-lights** (11 Dec): **the motion benchmark.** The user: "i really like this smooth 3D animations and motion of this reel... follow for future." See "Motion standard" below.
- **midnight-rooftop** (26 Dec): **the new quality bar** ("wowwww, just wowww"). Path-traced in Blender Cycles, not Three.js: glass bulb, the real terrace modelled in 3D, chrome countdown from the sea, 2026 to 2027 in sparks, ripple into the terrace photo.
- **after-the-noise** (29 Dec): **second benchmark.** Neon tubes driven by real party audio settle into the horizon, sunrise at Rock Beach, house and tub photos, filter coffee on the 3D terrace.
- **ocean-rise** (14 Dec) was rejected as "AI slop": wordplay script, Three.js water, plain house model. Never posted.

## Blender method (default for 3D hero shots since midnight-rooftop)

- Reuse the scripts in `midnight-rooftop/blender/`: `common.py` (helpers), `roof.py`, `sea.py`, `post.py` (bloom, photo parallax, ripple). HyperFrames only adds text and audio.
- Test at 34% size and 24 samples (about 2 s a frame) before any full render.
- Full render on this 8 GB Mac: 75%, 36 samples, `PD=0 DG=0`, batches of about 60 frames, about 10 s a frame.
- Chrome needs something bright behind the camera to reflect. Keep spark and firework brightness low or they go white.
- Encode JPG frames with `scale=in_range=full:out_range=tv`, or blacks turn grey.
- Sea, foam, boulders, neon and coffee: `after-the-noise/blender/` (`wave.py`, `ocean.py`, `cup.py`, `post.py` with haze, steam and parallax). Saturated neon needs the Standard view transform; sunrises need AgX.
- Text over a bright sky needs a full-width gradient from the top, never an oval shade.
- Powder, brass lamps, flames and marigolds: `newyear-kolam/blender/kolam.py`. Keep still scenes fast with `PD=1`, and after the last edit to a finishing script, test one frame from every scene before the export.
- Before building, ask about anything in the brief that clashes with the facts, and whether the dates are still free.

Rejected or weak:
- **homes-shield** (1 Nov): abstract dome and worry cards, hypothetical hook. Under 100 views, "bland".
- **homes-partners** (8 Nov): reused the White Town street from an earlier reel.
- **slow-morning v1** (13 Nov): floating low-poly island, "looks cheap / toy-like".
- **exploded-floors v1** (7 Dec): plain white studio model, "mid". Fixed with real-house detail (below).

## Motion standard (from string-lights, follow on every reel)

- **One light or object leads the eye, and the camera follows it.** Open on an extreme close-up of one realistic object, chase it, then pull back wide to reveal what it was part of.
- **The camera never stops and never jerks.** Every move eases in and out (sine, power2 or power3), and a slow drift covers every hold.
- **Scenes hand over through motion:** surge into a flash, a truck along the wire, a dive into a photo that becomes full-screen. No plain cuts between static frames.
- **Things wake up one by one,** staggered about 0.2 s, each with a flicker, a small physical kick and its own sound (rising notes).
- **Real physics:** sway, sag, settle. Realistic materials (glass, filament, brass, plaster), warm lights that fall on a textured wall.
- **The real photo changes too:** dark to lit, with the light sweeping across it, not a plain zoom.
- **Music is muffled until the reveal, then drops** on the cut. The last frame returns to the first, so it loops.
- Copy these principles, never the bulbs, wire or words themselves.

## What "rich detail" means for the house

When the house appears in 3D, match the real front and rooms:
- Textured white plaster, a white louvred panel, black-framed glass fronts.
- Corrugated terracotta sunshades on each floor, terracotta bands.
- A low compound wall with terracotta jali, the black grill gate, bougainvillea climbing the left side, yellow neighbours.
- Inside: wood plank floors, warm lamps that light the room, teal curtains, teak beds with linen and olive or peach quilts, wooden sofas, cane tables and rocking chairs, jute rugs, framed prints, potted plants.
- Rooftop: beige tiles, gold pergola with a solar-panel roof, string lights, stone benches, potted palms.
- Light: warm sunset or soft studio light with real shadows, never flat.

## Already used (rotate away from these)

| Date | Reel | World / metaphor | Hook formula | Voice | Music |
| --- | --- | --- | --- | --- | --- |
| 28 Oct | homes-3d | 3D house builds | "Stop leaving..." (now banned) | am_michael | upbeat |
| 7 Nov | newyear-rooftop | 3D rooftop, fireworks | deadline | | |
| 12 Nov | homes-pillars | Tamil street, golden pillars | loss | bm_george | Indian fusion |
| 13 Nov | guests-book | pop-up guest book | "We didn't write these" | af_heart | |
| 14 Nov | slow-morning-v2 | sunrise flat-lay | number list | bf_emma | |
| 17 Nov | earth-zoom | satellite zoom | "Don't trust..." | bf_isabella | cinematic ambient |
| 19 Nov | newyear-countdown | countdown | "Only 43 days..." | am_michael | |
| 22 Nov | five-keys | brass keys on walnut | "Don't book..." | am_adam | deep house |
| 24 Nov | map-pins | white architect's model, pins + thread | consequence warning | af_nova | bossa nova |
| 27 Nov | floor-select | open-world game select | question + command | af_sky | synthwave |
| 7 Dec | sand-house | glowing particles + bloom | "Most of you lose..." | bm_george | chillhop |
| 10 Dec | exploded-floors | exploded house model | "4 levels, 1 bathtub" | am_michael | product plucks |
| 11 Dec | string-lights | bulbs on a wire spell ROOFTOP NIGHTS | "9 PM in Pondy..." (accusing question) | af_heart | French nu-disco, muffled then drop |
| 26 Dec | midnight-rooftop | bulb to rooftop to sea, chrome countdown | "Before the clock strikes 12..." | bf_isabella | piano and strings, swell at 2027 |
| 29 Dec | after-the-noise | neon sound wave becomes the sunrise horizon, terrace coffee | "December was loud." (contrast) | bf_emma | EDM noise, then solo nylon guitar |
| 1 Jan 2027 | newyear-kolam | doorstep kolam in powder, brass lamps count 3-2-1, 2026 to 2027 in gold powder | "Thank you, 2026" (gratitude) | none | santoor and acoustic guitar |

Banned openers: "Stop...". "Don't..." has been used twice, so rest it. The "autos" angle (wasting time in autos) has been used, so pick a new stake.

## Script

1. Read the last few hooks in `~/.claude/instagram/log.md` first.
2. Write five or more hooks on different formulas and score them: `python3 ~/.claude/skills/ig-reel/hookscore.py hooks.txt`. The hook needs real stakes (a loss, a number, "you"). Pick the best one that doesn't repeat recent formulas, aiming for a score of 75 or more.
3. Time the script: `beats.py script.txt --target 22-28`. Split any line over 4 s into two voice clips with a screen change between them.
4. Humanize: `ig-human/detect.py`, aiming for PASS (75+). Contractions and varied sentence lengths fix most scores.
5. End with a loop word that echoes the hook.

## Voice and music

- Voice: Kokoro, `npx -y hyperframes@0.9.90 tts "<line>" -v <voice> -s 1.08 -o rN.wav`, one file per line. Then `silenceremove` both ends, `atempo=1.03`, `loudnorm=I=-16`. English voices: af_heart, af_nova, af_sky, am_adam, am_michael, bf_emma, bf_isabella, bm_george. Check pronunciation with `hyperframes transcribe`.
- Music: `~/.local/share/hyperframes/py/bin/python reels/musicgen_mps.py "<new genre prompt>" 27 raw.wav` (the Apple GPU, about 3 minutes; run it in the background). Trim to length, fade out, `loudnorm=I=-16`.
- SFX: copy the bundled set from any recent reel's `assets/sfx` (whoosh, pop, click, riser, impact, sparkle, chime, notification). Place a sound on every visible action.

## Build (HyperFrames + Three.js)

- 1080x1920, 30 fps, 21 to 28 s. Text between y=250 and y=1440, nothing important in the right 230 px.
- One GSAP timeline `tl` registered as `window.__timelines['main']`. The 3D state lives in a separate paused timeline `st` tweening an object `S`, drawn from `window.addEventListener('hf-seek', e => { st.totalTime(e.detail.time); draw(); })`.
- Three.js 0.160: the UMD build for simple scenes, or ES modules with an importmap when you need addons (`UnrealBloomPass`, `RoomEnvironment`, `EffectComposer`).
- `renderer({ preserveDrawingBuffer: true })`. Move content with `camera.setViewOffset(1080, 1920, x, y, ...)`: a positive y moves content up, a negative x moves it right.
- Lessons learned:
  - Images used in canvas textures must be `<img>` tags in the DOM, or the renderer may capture before they load.
  - Sample text and photo pixels from a 2D canvas instead of fetching fonts.
  - Avoid `const top` (it clashes with `window.top`).
  - Don't tween letterSpacing.
  - CSS 3D text doesn't render, so drive it from `draw()`.
  - For glow over a CSS sky, use custom blending.
  - Additive particles wash out when dense, so lower the brightness for text shapes.
  - Keep only one root `index.html`: a backup copy in the folder doubles the audio.
- Check: `npx hyperframes check`, then `snapshot --at t --no-end` at 6 to 8 key moments. Tile them into one contact sheet and look at it before rendering. Fix cropping, overlaps and blown-out colour.
- Render: `npx hyperframes render --quality delivery --gpu --browser-gpu -o renders/raw.mp4`, then `ffmpeg -c:v h264_videotoolbox -b:v 9-10M -af loudnorm=I=-14:TP=-1.5 -movflags +faststart`.
- Environment: `HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_PYTHON=~/.local/share/hyperframes/py/bin/python`.
- Save `script.txt`, `caption.txt` and `SOURCE.txt` (facts and sources, hook score, voice, music) in the reel folder.

## Caption

- First line = the hook. Five hashtags. One ask ("link in bio" plus WhatsApp +91 88704 67560).
- Lint: `ig-caption/caption.py caption.txt --keywords "pondicherry,white town"` should read READY. `ig-human/detect.py` should PASS.
- Repeat any terrace or price caveat from the video.

## Posting

1. The user approves and picks a time.
2. Copy the mp4 to `media/ig/<date>-<name>/reel.mp4`, add the entry to `posts.json` (`media` is a list), commit, push, and check that the raw GitHub URL returns 200.
3. **"Post now":** check `gh run list` first, so no other run is in progress. Then `gh workflow run post.yml -R Infant26/airbnb-autopost`, `gh run watch`, `git pull`, and confirm the media_id.
4. **Scheduled:** GitHub's timer can run 30 minutes to 3 hours late. Don't also fire a Mac trigger: on 17 Nov a late Mac trigger raced the timer and posted the reel twice. If the user wants it on time, post by hand at the time, after checking that it isn't already posted.
5. Add the result to `~/.claude/instagram/log.md` (time, media_id).
6. The user posts stories and replies to comments themselves.
