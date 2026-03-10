# bbing

A command-line game where you play an amateur bodybuilder through a 12-week prep.

## Run

```bash
python3 bodybuilding_game.py
```

## What you manage each week

- Training days (3-6)
- Session intensity (1-10)
- Daily calorie surplus/deficit (-500 to 500)
- Average sleep hours (5.5-9.5)

The simulation tracks numeric stats behind the scenes, including:

- Body weight and body fat
- Muscle circumference (chest, arms, thighs)
- Strength progression (bench/squat/deadlift 5-rep estimates)
- Fatigue and confidence

## Test

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```
