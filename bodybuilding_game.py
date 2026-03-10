"""CLI game: Amateur Bodybuilder Journey.

A lightweight management simulation where the player plans weekly training,
nutrition, and recovery over a 12-week prep.
"""

from __future__ import annotations

from dataclasses import dataclass


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


@dataclass
class Player:
    week: int = 1
    weight_kg: float = 72.0
    body_fat_pct: float = 15.0
    chest_cm: float = 101.0
    arms_cm: float = 34.0
    thighs_cm: float = 56.0
    strength_bench: float = 60.0
    strength_squat: float = 90.0
    strength_deadlift: float = 110.0
    fatigue: float = 15.0
    confidence: float = 50.0

    @property
    def lean_mass_kg(self) -> float:
        return self.weight_kg * (1 - self.body_fat_pct / 100)

    @property
    def total_strength(self) -> float:
        return self.strength_bench + self.strength_squat + self.strength_deadlift

    @property
    def physique_score(self) -> float:
        return (
            self.lean_mass_kg * 4.2
            + (100 - self.body_fat_pct) * 1.8
            + self.chest_cm * 0.8
            + self.arms_cm * 1.4
            + self.thighs_cm * 0.9
        )


def estimate_tdee(weight_kg: float, training_days: int, fatigue: float) -> float:
    baseline = 24 * weight_kg + 550
    activity = training_days * 140
    fatigue_penalty = fatigue * 5
    return baseline + activity - fatigue_penalty


def weekly_update(
    player: Player,
    training_days: int,
    intensity: int,
    surplus_kcal_per_day: int,
    sleep_hours: float,
) -> tuple[str, str]:
    """Apply one week of updates and return (summary, note)."""

    tdee = estimate_tdee(player.weight_kg, training_days, player.fatigue)
    weekly_surplus = surplus_kcal_per_day * 7


    # Training quality: volume from intensity and frequency, reduced by fatigue.
    effective_sessions = training_days * clamp(1 - player.fatigue / 130, 0.5, 1.05)
    volume_factor = effective_sessions * (0.65 + intensity / 10)

    # Muscle gain or loss in kg/week from volume + calorie context + sleep.
    sleep_bonus = (sleep_hours - 7.0) * 0.035
    calorie_factor = clamp(weekly_surplus / 7000, -0.45, 0.55)
    muscle_delta = (volume_factor * 0.045) + calorie_factor * 0.22 + sleep_bonus
    muscle_delta = clamp(muscle_delta, -0.15, 0.32)

    # Fat mass change from calorie surplus and training stimulus.
    fat_delta = (weekly_surplus / 7700) - (training_days * intensity * 0.0024)
    fat_delta = clamp(fat_delta, -0.5, 0.45)

    # Update weight/body fat from lean+fat deltas.
    current_lean = player.lean_mass_kg
    current_fat = player.weight_kg - current_lean
    next_lean = max(40.0, current_lean + muscle_delta)
    next_fat = max(3.0, current_fat + fat_delta)
    player.weight_kg = next_lean + next_fat
    player.body_fat_pct = clamp((next_fat / player.weight_kg) * 100, 5.0, 35.0)

    # Circumference changes (cm/week).
    player.chest_cm += clamp(muscle_delta * 1.7 + intensity * 0.03, -0.35, 0.6)
    player.arms_cm += clamp(muscle_delta * 1.2 + training_days * 0.02, -0.25, 0.45)
    player.thighs_cm += clamp(muscle_delta * 1.5 + intensity * 0.025, -0.3, 0.5)

    # Strength progression uses volume and recovery.
    recovery = clamp((sleep_hours - 6.5) * 0.25 - player.fatigue * 0.01, -0.4, 0.4)
    strength_gain = clamp(0.22 * volume_factor + recovery + muscle_delta * 1.1, -1.2, 2.5)
    player.strength_bench += strength_gain * 0.6
    player.strength_squat += strength_gain * 0.9
    player.strength_deadlift += strength_gain * 1.0

    # Fatigue and confidence management.
    fatigue_change = training_days * (0.8 + intensity * 0.12) - sleep_hours * 1.2
    player.fatigue = clamp(player.fatigue + fatigue_change, 5.0, 95.0)
    confidence_change = muscle_delta * 12 + strength_gain * 2 - max(0, player.fatigue - 55) * 0.1
    player.confidence = clamp(player.confidence + confidence_change, 0.0, 100.0)

    # Friendly summary.
    summary = (
        f"Week {player.week:02d} results: "
        f"BW {player.weight_kg:.1f} kg | BF {player.body_fat_pct:.1f}% | "
        f"Chest {player.chest_cm:.1f} cm | Arms {player.arms_cm:.1f} cm | "
        f"Thighs {player.thighs_cm:.1f} cm"
    )

    workout_volume = int(training_days * (intensity * 4) * 5)  # rough sets*reps proxy
    maintenance_hint = int(tdee)
    note = (
        "Training log: "
        f"Bench {player.strength_bench:.1f}kg x 5, "
        f"Squat {player.strength_squat:.1f}kg x 5, "
        f"Deadlift {player.strength_deadlift:.1f}kg x 5, "
        f"Weekly volume index {workout_volume} | TDEE ~{maintenance_hint} kcal/day."
    )

    player.week += 1
    return summary, note


def ask_int(prompt: str, low: int, high: int) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            val = int(raw)
        except ValueError:
            print("Enter a whole number.")
            continue
        if low <= val <= high:
            return val
        print(f"Choose a value between {low} and {high}.")


def ask_float(prompt: str, low: float, high: float) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            val = float(raw)
        except ValueError:
            print("Enter a number.")
            continue
        if low <= val <= high:
            return val
        print(f"Choose a value between {low} and {high}.")


def endgame_report(player: Player) -> str:
    performance = player.physique_score + player.total_strength * 0.6 + player.confidence * 1.2
    if performance >= 870:
        rank = "Local Champion"
    elif performance >= 810:
        rank = "Crowd Favorite"
    elif performance >= 750:
        rank = "Solid Amateur"
    else:
        rank = "Still Bulking"

    return (
        "\n=== Final Results ===\n"
        f"Bodyweight: {player.weight_kg:.1f} kg\n"
        f"Body fat: {player.body_fat_pct:.1f}%\n"
        f"Measurements (cm): chest {player.chest_cm:.1f}, arms {player.arms_cm:.1f}, thighs {player.thighs_cm:.1f}\n"
        f"Best 5-rep estimates (kg): bench {player.strength_bench:.1f}, squat {player.strength_squat:.1f}, deadlift {player.strength_deadlift:.1f}\n"
        f"Confidence: {player.confidence:.0f}/100\n"
        f"Rank achieved: {rank}\n"
    )


def main() -> None:
    print("Amateur Bodybuilder: 12-Week Prep")
    print("Manage training, calories, and recovery to step on stage in top form.\n")

    player = Player()

    while player.week <= 12:
        print(f"\n--- Week {player.week} plan ---")
        training_days = ask_int("Training days this week (3-6): ", 3, 6)
        intensity = ask_int("Session intensity (1-10): ", 1, 10)
        surplus = ask_int("Daily calorie surplus/deficit (-500 to 500): ", -500, 500)
        sleep = ask_float("Average sleep hours/night (5.5-9.5): ", 5.5, 9.5)

        summary, note = weekly_update(player, training_days, intensity, surplus, sleep)
        print(summary)
        print(note)
        print(f"Recovery stats: fatigue {player.fatigue:.1f}/100 | confidence {player.confidence:.1f}/100")

    print(endgame_report(player))


if __name__ == "__main__":
    main()
