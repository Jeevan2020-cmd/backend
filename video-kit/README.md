# Video kit (JSandhu AI Reels)

Working example from `2026-12-14 - why you feel behind with AI` (v3). Copy into a video's `working/` folder and adapt.

1. `cut.py`: joins the clips' audio sample-exactly, builds the cut list from long pauses (> 0.7 s) plus manual
   removals (fillers, retakes), renders `roughcut.mov`. Framing changes only at real cuts (1.0 / 1.08).
2. Transcribe `roughcut.mov` (Descript) and save it as `rough.srt`. `build.py` turns it into word timings and gives
   `cue("phrase")` for timing.
3. `anim/gen.py`: the beats. Props (paper sheets, sticky notes, phone, ticket, notebook, blocks, booklet), the
   full-screen flip, navy pop-in captions and the end card, all timed with `cue()`. `timeline.js` holds the motion
   vocabulary: `slap`, `drop`, `toss`, `write` (handwriting wipe), `draw` (ink stroke), `stamp`, `pop`, `grow`,
   `nudge`. `style.css` is the look.
4. `npm i gsap@3` and copy `node_modules/gsap/dist/gsap.min.js` into `anim/`. Then run `python3 anim/gen.py`, and
   `node anim/render.js <from> <to> anim/frames` in 4 parallel ranges (about 1 minute for 85 s of video).
5. `anim/composite.sh`: normalises loudness (-14 target, ~-15 LUFS out), pads the end card, overlays the frames.

Props sit beside his face (x 34 or 806, y ~330-750); captions are at y 1184.
