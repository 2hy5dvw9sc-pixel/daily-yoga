# Daily yoga

A yoga app with a different guided routine for each day of the week and an animated figure for every pose.

![All 79 poses, animated](docs/poses.gif)

## What it does

- **Five levels**: Novice, Beginner, Improver, Advanced and Guru
- **35 routines**, one per weekday at each level, from Monday wake-up to Slow Sunday
- **Plan builder**: say how you feel, what to work on and what to avoid, and get your own seven-day plan
- **79 animated poses** in a library you can search by name or area, and filter by level and type
- **Guided sessions** of 5, 10, 15 or 20 minutes, with a countdown, breathing cues and automatic side switching
- **Natural voice guide**: Heart (American, the default) or Emma (British)
- **Pose check**: turn on the front or back camera, hold a pose and get a score out of 100, with what you're doing well, what to adjust and why. Covers 43 poses. Video is processed on the device and never saved or sent
- **Six guided meditations** of 3 to 20 minutes: simple breathing, calming breath, body scan, kindness, gratitude and sleep
- **Gentle music** with an occasional chime: warm pads, slow piano, harp, bamboo flute, singing bowls, ocean waves, rain and birds, or a mix that changes through the session. The volume slider remembers your setting. All made live in the browser
- A daily streak saved in your browser
- Light and dark themes, and reduced-motion support

## Run it

Open `index.html` in a browser. There is nothing to install or build. The pose check needs the hosted version (or `localhost`), because browsers only allow the camera on secure pages. It loads Google's MediaPipe Pose Landmarker the first time you use it.

To host it, turn on GitHub Pages for the `main` branch in the repository settings.

## Change it

Everything is in `index.html`:

- `P` holds the poses, as hip position, spine angles, and hand and foot targets. Elbows and knees are worked out from those. Some poses are drawn from the front or from above.
- `X` holds the exercises: which poses to move between, timing and cues.
- `R` holds the routines, Sunday first, with one list per level.
- `NEEDS` sets the level where each harder pose first appears.
- `T` tags what each pose works on and asks of the body, and `M` holds the moods. The plan builder uses both.
- `MED` holds the meditation scripts, and `plan` spaces them over the time chosen.
- `CHECK` lists the poses the camera can score, and `judge` does the scoring.

`python3 tools/check.py` checks that hands, feet and joints land where each pose needs them, runs through a session, and redraws the pictures in `docs/`. It needs Playwright and Pillow.

Before releasing any change to `index.html`, run `python3 tools/stamp.py`. Phones with a saved copy use that version to spot the update.

## Voice recordings

The clips in `voice/` are AI-generated with [Kokoro](https://github.com/hexgrad/kokoro) (Apache 2.0), one per sentence. After changing any wording, run `python3 tools/voice_lines.py` and push: a GitHub Action records the new sentences and commits them. Until then, a changed line is read by the device's own voice.

## Safety

Move within a comfortable range and stop if anything hurts. If you're pregnant, injured or managing a health condition, check with a professional first.

Advanced and Guru include deep backbends and upside-down poses. Learn those with a teacher first, and skip them if you're pregnant or have neck, eye, heart or blood pressure problems.
