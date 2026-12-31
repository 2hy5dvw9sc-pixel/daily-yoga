# Daily yoga

A yoga app with a different guided routine for each day of the week and an animated figure for every pose.

![All 20 poses, animated](docs/poses.gif)

## What it does

- **Seven routines**, one per weekday, from Monday wake-up to Slow Sunday
- **20 animated poses** in a library you can filter: warm up, strength, stretch, balance and calm
- **Guided sessions** of 5, 10 or 15 minutes, with a countdown, breathing cues and automatic side switching
- **Optional chime** between poses, and a daily streak saved in your browser
- Light and dark themes, and reduced-motion support

## Run it

Open `index.html` in a browser. There is nothing to install or build.

To host it, turn on GitHub Pages for the `main` branch in the repository settings.

## Change it

Everything is in `index.html`:

- `P` holds the poses, as hip position, spine angles, and hand and foot targets. Elbows and knees are worked out from those.
- `X` holds the exercises: which poses to move between, timing and cues.
- `R` holds the routines, Sunday first.

`python3 tools/check.py` checks that hands, feet and joints land where each pose needs them, runs through a session, and redraws the pictures in `docs/`. It needs Playwright and Pillow.

## Safety

Move within a comfortable range and stop if anything hurts. If you're pregnant, injured or managing a health condition, check with a professional first.
