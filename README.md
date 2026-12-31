# Daily yoga

A yoga app with a different guided routine for each day of the week and an animated figure for every pose.

![All 26 poses, animated](docs/poses.gif)

## What it does

- **Five levels**: Novice, Beginner, Improver, Advanced and Guru
- **35 routines**, one per weekday at each level, from Monday wake-up to Slow Sunday
- **Plan builder**: say how you feel, what to work on and what to avoid, and get your own seven-day plan
- **26 animated poses** in a library you can filter: warm up, strength, stretch, balance and calm
- **Guided sessions** of 5, 10, 15 or 20 minutes, with a countdown, breathing cues and automatic side switching
- **Voice guide** that welcomes you, explains each pose and then guides your breath, using your device's own voices, with a picker to choose one by ear
- **Optional chime** between poses, and a daily streak saved in your browser
- Light and dark themes, and reduced-motion support

## Run it

Open `index.html` in a browser. There is nothing to install or build.

To host it, turn on GitHub Pages for the `main` branch in the repository settings.

## Change it

Everything is in `index.html`:

- `P` holds the poses, as hip position, spine angles, and hand and foot targets. Elbows and knees are worked out from those.
- `X` holds the exercises: which poses to move between, timing and cues.
- `R` holds the routines, Sunday first, with one list per level.
- `NEEDS` sets the level where each harder pose first appears.
- `T` tags what each pose works on and asks of the body, and `M` holds the moods. The plan builder uses both.

`python3 tools/check.py` checks that hands, feet and joints land where each pose needs them, runs through a session, and redraws the pictures in `docs/`. It needs Playwright and Pillow.

## Safety

Move within a comfortable range and stop if anything hurts. If you're pregnant, injured or managing a health condition, check with a professional first.

Advanced and Guru include deep backbends and upside-down poses. Learn those with a teacher first, and skip them if you're pregnant or have neck, eye, heart or blood pressure problems.
