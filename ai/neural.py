"""A tiny online-trained neural network for citizen action evaluation.

Pure Python implementation: one hidden layer, tanh activations and SGD.
It learns from an agent's own observed action outcomes; it is not pretrained.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from ai.models import ActionOption, NeedState, Personality


INPUT_COUNT = 33


def action_features(action: ActionOption, needs: NeedState, personality: Personality,
                    skills: dict[str, float] | None = None,
                    previous_outcome: float = 0.0) -> tuple[float, ...]:
    """Encode an available action and the citizen's current state as 33 bounded inputs."""
    # Keep the established 33-input checkpoint compatible. Thirst is handled by
    # the explainable decision score until a separately versioned model is trained.
    feature_needs = tuple(need for need in needs.values if need.value != "thirst")
    values = [needs.urgency(need) / 100.0 for need in feature_needs]
    values.extend((action.need_relief.get(need, 0.0) + 100.0) / 200.0
                  for need in feature_needs)
    values.extend((action.risk, action.energy_cost, 1.0 if action.social else 0.0))
    values.extend(personality.as_dict().values())
    values.extend((action.personality_affinity.get(trait, 0.0) + 1.0) / 2.0
                  for trait in personality.as_dict())
    learned_skills = skills or {}
    if action.skill_requirements:
        readiness = sum(
            min(1.0, learned_skills.get(domain, 0.0) / max(required, 0.01))
            for domain, required in action.skill_requirements.items()
        ) / len(action.skill_requirements)
    else:
        readiness = 0.5
    values.append(readiness)
    values.append(max(0.0, min(1.0, (previous_outcome + 1.0) / 2.0)))
    if len(values) != INPUT_COUNT:
        raise RuntimeError(f"Expected {INPUT_COUNT} features, got {len(values)}")
    return tuple(max(0.0, min(1.0, float(value))) for value in values)


class NeuralActionModel:
    """A per-citizen multilayer perceptron trained incrementally from experience."""

    def __init__(self, input_count: int = INPUT_COUNT, hidden_count: int = 8,
                 learning_rate: float = 0.08, seed: int = 0):
        if input_count != INPUT_COUNT:
            raise ValueError(f"input_count must be {INPUT_COUNT}")
        if hidden_count < 1 or learning_rate <= 0:
            raise ValueError("hidden_count and learning_rate must be positive")
        self.input_count = input_count
        self.hidden_count = hidden_count
        self.learning_rate = learning_rate
        rng = random.Random(seed)
        scale = 1.0 / math.sqrt(input_count)
        self.w1 = [[rng.uniform(-scale, scale) for _ in range(input_count)]
                   for _ in range(hidden_count)]
        self.b1 = [0.0] * hidden_count
        self.w2 = [rng.uniform(-scale, scale) for _ in range(hidden_count)]
        self.b2 = 0.0
        self.training_examples = 0
        self.online_training_examples = 0
        self.last_loss = 0.0

    @classmethod
    def from_checkpoint(cls, path: str | Path, seed: int = 0) -> "NeuralActionModel":
        """Load trained weights while giving each citizen independent mutable copies."""
        checkpoint = json.loads(Path(path).read_text(encoding="utf-8"))
        if checkpoint.get("format_version") != 1 or checkpoint.get("input_count") != INPUT_COUNT:
            raise ValueError("Unsupported or incompatible neural checkpoint")
        hidden_count = int(checkpoint["hidden_count"])
        model = cls(hidden_count=hidden_count, learning_rate=float(checkpoint["learning_rate"]), seed=seed)
        weights = checkpoint["weights"]
        if len(weights["w1"]) != hidden_count or any(len(row) != INPUT_COUNT for row in weights["w1"]):
            raise ValueError("Invalid first-layer checkpoint dimensions")
        if len(weights["w2"]) != hidden_count or len(weights["b1"]) != hidden_count:
            raise ValueError("Invalid second-layer checkpoint dimensions")
        model.w1 = [list(map(float, row)) for row in weights["w1"]]
        model.b1 = list(map(float, weights["b1"])); model.w2 = list(map(float, weights["w2"]))
        model.b2 = float(weights["b2"])
        model.training_examples = int(checkpoint.get("training_examples", 0))
        model.online_training_examples = 0
        model.pretraining_info = {key: checkpoint[key] for key in (
            "synthetic_training_scenarios", "epochs", "held_out_scenarios",
            "held_out_mse_before", "held_out_mse_after", "optimizer_updates")}
        return model

    @staticmethod
    def _sigmoid(value: float) -> float:
        value = max(-30.0, min(30.0, value))
        return 1.0 / (1.0 + math.exp(-value))

    def _forward(self, features: tuple[float, ...]):
        if len(features) != self.input_count:
            raise ValueError(f"Expected {self.input_count} input features")
        hidden = [
            math.tanh(sum(weight * value for weight, value in zip(row, features)) + bias)
            for row, bias in zip(self.w1, self.b1)
        ]
        output = self._sigmoid(sum(w * h for w, h in zip(self.w2, hidden)) + self.b2)
        return hidden, output

    def predict(self, features: tuple[float, ...]) -> float:
        """Return predicted outcome quality from 0 (poor) to 1 (good)."""
        return self._forward(tuple(features))[1]

    def train(self, features: tuple[float, ...], target: float,
              epochs: int = 24) -> float:
        """Train on one observed outcome and return the final squared error."""
        if not 0.0 <= target <= 1.0:
            raise ValueError("target must be between 0 and 1")
        if epochs < 1:
            raise ValueError("epochs must be at least 1")
        features = tuple(features)
        for _ in range(epochs):
            hidden, output = self._forward(features)
            error = output - target
            delta_out = 2.0 * error * output * (1.0 - output)
            old_w2 = self.w2[:]
            for index in range(self.hidden_count):
                self.w2[index] -= self.learning_rate * delta_out * hidden[index]
            self.b2 -= self.learning_rate * delta_out
            for index in range(self.hidden_count):
                delta_hidden = delta_out * old_w2[index] * (1.0 - hidden[index] ** 2)
                for feature_index, value in enumerate(features):
                    self.w1[index][feature_index] -= (
                        self.learning_rate * delta_hidden * value
                    )
                self.b1[index] -= self.learning_rate * delta_hidden
        self.training_examples += 1
        self.online_training_examples += 1
        self.last_loss = (self.predict(features) - target) ** 2
        return self.last_loss

    def status(self) -> dict:
        return {
            "type": "one-hidden-layer multilayer perceptron",
            "input_count": self.input_count,
            "hidden_count": self.hidden_count,
            "output_count": 1,
            "training_examples": self.training_examples,
            "online_training_examples": self.online_training_examples,
            "last_loss": round(self.last_loss, 6),
            "learning_rate": self.learning_rate,
            "pretraining": getattr(self, "pretraining_info", None),
        }
