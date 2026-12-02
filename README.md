# Stick Man Code Quest

A black-and-white 2D stick man game that explains 15 computer programming questions in C++, R and Python.

## What is inside

- 15 levels: C++ (1-5), R (6-10), Python (11-15)
- 60 step-by-step explanation signs with stick figure animations
- 45 level quiz questions and a 12-question boss battle
- Optional sound and read-aloud voice

## How to play

1. Pick a level.
2. Walk to each sign: hold the arrow button and tap **Jump** over rocks, or tap **Auto walk**. On a keyboard, use the arrow keys and Space.
3. Tap **Next** to watch each idea.
4. Answer 3 questions to open the gate and earn stars.

Progress is saved only in the browser you play on.

## Run it

The whole game is one file, `index.html`. Open it in a web browser, or host it with GitHub Pages.

## Quality checks

The repository includes a dependency-free static HTML audit. It checks the document language, title and viewport, duplicate IDs, accessible names for the visible controls and canvas, image alternative-text attributes, and local script/style assets. These checks are useful safeguards, not a complete WCAG conformance audit or a replacement for testing the game with a keyboard and assistive technology.

Run the same checks used by GitHub Actions:

```bash
python -m unittest discover -s tests -p "test_site_quality.py" -v
python scripts/check_site.py
```
