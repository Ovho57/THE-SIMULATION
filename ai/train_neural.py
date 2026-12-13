"""Reproduce the small synthetic pretraining run for the citizen action network.

Run from the repository root:
    python -m ai.train_neural

The generated labels are a transparent teaching heuristic, not observations from
real citizens. The checkpoint is a warm start; citizens continue learning online.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from ai.neural import INPUT_COUNT, NeuralActionModel


def make_scenario(rng: random.Random) -> tuple[tuple[float, ...], float]:
    urgency = [rng.random() for _ in range(7)]
    relief = [rng.random() for _ in range(7)]
    risk, energy = rng.random(), rng.random()
    social = float(rng.random() < 0.3)
    personality = [rng.random() for _ in range(7)]
    affinity = [rng.random() for _ in range(7)]
    skill, previous = rng.random(), rng.random()
    features = tuple(
        urgency + relief + [risk, energy, social] + personality + affinity
        + [skill, previous]
    )
    benefit = sum(u * max(0.0, (r - 0.5) * 2.0)
                  for u, r in zip(urgency, relief)) / 7.0
    risk_penalty = risk * (0.25 + 0.55 * personality[3])
    energy_penalty = energy * (0.12 + 0.38 * urgency[1])
    affinity_fit = sum((2*a - 1) * (2*p - 1)
                       for a, p in zip(affinity, personality)) / 14.0
    social_fit = social * urgency[3] * 0.25
    skill_bonus = (skill - 0.5) * 0.18
    experience_bonus = (previous - 0.5) * 0.12
    raw = (0.42 + benefit * 0.55 - risk_penalty * 0.24
           - energy_penalty * 0.22 + affinity_fit * 0.16
           + social_fit + skill_bonus + experience_bonus)
    return features, max(0.02, min(0.98, raw))


def mean_squared_error(model: NeuralActionModel, data) -> float:
    return sum((model.predict(x) - y) ** 2 for x, y in data) / len(data)


def train_and_save() -> dict:
    rng = random.Random(20261213)
    data = [make_scenario(rng) for _ in range(3500)]
    training, validation = data[:3000], data[3000:]
    model = NeuralActionModel(learning_rate=0.035, seed=12345)
    before = mean_squared_error(model, validation)

    updates = 0
    for epoch in range(80):
        random.Random(9000 + epoch).shuffle(training)
        for features, target in training:
            model.train(features, target, epochs=1)
            updates += 1

    after = mean_squared_error(model, validation)
    model.training_examples = len(training)
    output = {
        "format_version": 1,
        "model_type": "one-hidden-layer-mlp",
        "input_count": INPUT_COUNT,
        "hidden_count": model.hidden_count,
        "output_count": 1,
        "learning_rate": 0.08,
        "training_seed": 20261213,
        "training_examples": len(training),
        "synthetic_training_scenarios": len(training),
        "epochs": 80,
        "held_out_scenarios": len(validation),
        "held_out_mse_before": before,
        "held_out_mse_after": after,
        "optimizer_updates": updates,
        "weights": {
            "w1": model.w1, "b1": model.b1,
            "w2": model.w2, "b2": model.b2,
        },
    }
    destination = Path(__file__).with_name("neural_checkpoint.json")
    destination.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    return {
        "checkpoint": str(destination),
        "training_scenarios": len(training),
        "validation_scenarios": len(validation),
        "epochs": 80,
        "optimizer_updates": updates,
        "validation_mse_before": round(before, 8),
        "validation_mse_after": round(after, 8),
    }


if __name__ == "__main__":
    print(json.dumps(train_and_save(), indent=2))
