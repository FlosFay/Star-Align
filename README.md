# Star Align (ดาราร้อยเรียง)

Envelope-style invitation page for the players of the Star Align campaign, in the Prismatic Reflections style.

Single static page, no build step. Audio files live in `assets/audio/`, so serve the folder from any static host (opening `index.html` directly also works, with the limits listed under Audio).

## Flow
1. Intro (v1.1–v1.2): a random real-constellation shape hides in the sky. The player follows a pulsing star, each tap reveals a run of lines, runes and light fragments (Memory of Stars). After a short hold the chart lights up, folds into a crystal, and the camera drifts into the envelope. Skip and Replay are always available. `prefers-reduced-motion` shows the finished chart with a "go to the letter" button.
2. Tap the crystal seal to open the envelope.
3. The letter slides out and types itself.

## Audio (v1.3)
Sound is off by default. Nothing is created, loaded or played until the player taps the sound switch (the browser autoplay rule, and the iOS one in particular). One tap turns the music on, and that single switch is the master control.

| Layer | What | How |
|---|---|---|
| BGM | Recorded music, one track per scene | Two `<audio>` elements routed through Web Audio gain nodes, crossfaded |
| SFX | Star tap, star found, chart lights up, crystal reveal, seal/chime, envelope and paper | Small procedural sounds, no files |
| Fallback | Old procedural drone/pad/bells | Used only if the mp3 files cannot play |

Scenes: **The Silent Night** (intro and discovery) → **The Stars Align** (revelation, envelope, and when the letter is folded back) → **A Letter to Remember** (reading the letter).

Architecture notes
- Graph: `BGM gain` and `SFX gain` → `master gain` → output. Each bus has its own internal volume (`AUD.bgm`, `AUD.sfx`, `AUD.master`); the page exposes one switch. Tune from the console with `starAlignAudio.setVolume('bgm', 0.5)` or by URL, `?bgm=0.5&sfx=0.8`.
- Media elements go through `MediaElementSource` because iOS ignores `element.volume`. On `file://` this is not allowed, so volume falls back to `element.volume`.
- Both elements are unlocked inside the sound-switch tap, so later scene changes can play without another gesture.
- `bgmGo(scene)` is the only way a track starts. It fades the old slot out as the new one fades in, so at most two tracks overlap and only during a crossfade. Asking for the track that is already playing does nothing.
- Loops dip softly before the end and swell back, to hide the seam.
- Delayed audio work (fade-out cleanup, prefetch of the next track after a 6 s delay) goes through `aLater`, one registry that `pagehide` clears. Intro timers still use `iLater`.
- Skip and Replay only call `bgmGo`, so there is no duplicate playback.
- A hidden tab stops all tracks and suspends the audio context; returning resumes the current scene with a fade-in. Pagehide stops everything.
- A tap after a blocked play or a system interruption (call, lock screen) retries.
- Production files are 112 kbps stereo mp3, normalised to about -20 LUFS, ~1.1–1.5 MB each. Untouched originals are in `assets/audio/source/` and are not loaded by the page.
- No SFX files were supplied, so Star Tap, Crystal Reveal and Envelope/Paper are synthesised in code. Swap them for samples later by replacing the functions `sfxTap`, `sfxCrystal`, `rustle`.

## Personalising a link
- `?to=Name` sets the recipient (default: นักผจญภัย)
- `?c=blue|violet|peach|mint|pink|coral` sets the player's light colour (without it, a random colour is picked on each visit)

Example: `index.html?to=Mira&c=mint`

To prepare links: add `?edit=1` to show the recipient name box and colour swatches under the envelope (hidden for players), then copy the `to` and `c` values into the link you send.

## Notes
- The letter text, date (Thu 3 Dec 2569, 14:00 ICT), meeting place and preparation line are final content, edit them in `index.html` (`.msg` and `.facts`).
- The "ฉันพร้อมออกเดินทาง" button does not send anything (no backend). After a tap it tells the player to confirm with the storyteller directly.
- The flower in the sign-off is decorative only.

## Deploying (GitHub Pages)
`index.html` is kept in the artifact format (no doctype or head). For hosting, `scripts/build-site.py` wraps it with doctype, charset, viewport and base reset into `site/`, and copies `assets/audio/` without `source/`.

- `python3 scripts/check.py` runs the pre-deploy checks (JS syntax, audio files present and under 6 MB, no stray external hosts, reduced-motion and visibility handling).
- `.github/workflows/pages.yml` runs both on every push to `main` and publishes `site/`. One-time setup: repo Settings → Pages → Source: GitHub Actions.
- Local preview: `python3 scripts/build-site.py && cd site && python3 -m http.server`.
