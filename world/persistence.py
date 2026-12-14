"""Safe, versioned JSON persistence for complete simulation sessions.

Only project-owned ai/world classes are reconstructed. No pickle or executable
object deserialization is used, so save files remain inspectable JSON.
"""
from __future__ import annotations

from collections import deque
from enum import Enum
import importlib
import json
import math
import random
from pathlib import Path
from typing import Any

from world.engine import WorldEngine
from world.models import MedievalWorld

SAVE_FORMAT = "the-simulation-world"
SAVE_VERSION = 1


class SaveFormatError(ValueError):
    """Raised when a save file is malformed, unsupported or unsafe."""


def _qualified_name(value: type) -> str:
    return f"{value.__module__}:{value.__qualname__}"


def _encode(value: Any, active: set[int] | None = None) -> Any:
    """Convert supported simulation state into JSON-compatible tagged values."""
    # str-backed enums must be handled before str, otherwise their type is lost.
    if isinstance(value, Enum):
        return {"$type": "enum", "class": _qualified_name(type(value)),
                "value": _encode(value.value, active)}
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Simulation state contains a non-finite number.")
        return value
    if active is None:
        active = set()
    identity = id(value)
    if identity in active:
        raise ValueError("A cycle was found in simulation state; refusing to save it.")
    active.add(identity)
    try:
        if isinstance(value, random.Random):
            return {"$type": "random", "state": _encode(value.getstate(), active)}
        if isinstance(value, deque):
            return {"$type": "deque", "maxlen": value.maxlen,
                    "items": [_encode(item, active) for item in value]}
        if isinstance(value, tuple):
            return {"$type": "tuple", "items": [_encode(item, active) for item in value]}
        if isinstance(value, list):
            return {"$type": "list", "items": [_encode(item, active) for item in value]}
        if isinstance(value, set):
            return {"$type": "set", "items": [_encode(item, active) for item in value]}
        if isinstance(value, frozenset):
            return {"$type": "frozenset", "items": [_encode(item, active) for item in value]}
        if isinstance(value, dict):
            return {"$type": "dict", "items": [
                [_encode(key, active), _encode(item, active)]
                for key, item in value.items()
            ]}
        cls = type(value)
        module = cls.__module__
        if not (module.startswith("ai.") or module.startswith("world.")):
            raise TypeError(f"Unsupported object in simulation state: {module}.{cls.__name__}")
        state = getattr(value, "__dict__", None)
        if state is None:
            raise TypeError(f"Unsupported slotted object: {module}.{cls.__name__}")
        return {"$type": "object", "class": _qualified_name(cls),
                "state": _encode(state, active)}
    finally:
        active.remove(identity)


def _resolve_class(name: str) -> type:
    module_name, separator, qualified = name.partition(":")
    if not separator or not (module_name.startswith("ai.") or module_name.startswith("world.")):
        raise SaveFormatError("Save file requested a class outside the simulation packages.")
    try:
        value: Any = importlib.import_module(module_name)
        for part in qualified.split("."):
            value = getattr(value, part)
    except (ImportError, AttributeError) as error:
        raise SaveFormatError(f"Unknown saved class: {name}") from error
    if not isinstance(value, type):
        raise SaveFormatError(f"Saved class reference is invalid: {name}")
    return value


def _decode(value: Any) -> Any:
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if not isinstance(value, dict) or "$type" not in value:
        raise SaveFormatError("Malformed tagged value in save file.")
    kind = value["$type"]
    if kind == "enum":
        cls = _resolve_class(value["class"])
        if not issubclass(cls, Enum):
            raise SaveFormatError("Saved enum class is not an enum.")
        return cls(_decode(value["value"]))
    if kind == "random":
        generator = random.Random()
        generator.setstate(_decode(value["state"]))
        return generator
    if kind in {"tuple", "list", "set", "frozenset", "deque"}:
        items = [_decode(item) for item in value["items"]]
        if kind == "tuple":
            return tuple(items)
        if kind == "list":
            return items
        if kind == "set":
            return set(items)
        if kind == "frozenset":
            return frozenset(items)
        return deque(items, maxlen=value["maxlen"])
    if kind == "dict":
        return {_decode(key): _decode(item) for key, item in value["items"]}
    if kind == "object":
        cls = _resolve_class(value["class"])
        instance = object.__new__(cls)
        state = _decode(value["state"])
        if not isinstance(state, dict):
            raise SaveFormatError("Saved object state must be a dictionary.")
        for key, item in state.items():
            object.__setattr__(instance, key, item)
        return instance
    raise SaveFormatError(f"Unknown saved value type: {kind}")


def save_world(world: MedievalWorld, engine: WorldEngine,
               path: str | Path) -> Path:
    """Atomically save the world and the engine state needed to resume it."""
    if engine.world is not world:
        raise ValueError("The supplied engine must belong to the supplied world.")
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "format": SAVE_FORMAT,
        "version": SAVE_VERSION,
        "world": _encode(world),
        "engine": _encode({
            "random": engine.random,
            "events": engine.events,
            "last_day": engine._last_day,
            "last_year": engine._last_year,
            "communication": engine.communication,
        }),
    }
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        temporary.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(destination)
    finally:
        if temporary.exists():
            temporary.unlink()
    return destination


def load_world(path: str | Path) -> tuple[MedievalWorld, WorldEngine]:
    """Load a saved world and reconstruct an engine that continues its timeline."""
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SaveFormatError(f"Could not read world save: {error}") from error
    if not isinstance(payload, dict) or payload.get("format") != SAVE_FORMAT:
        raise SaveFormatError("This file is not a THE SIMULATION world save.")
    if payload.get("version") != SAVE_VERSION:
        raise SaveFormatError(f"Unsupported save version: {payload.get('version')!r}")
    world = _decode(payload.get("world"))
    engine_state = _decode(payload.get("engine"))
    if not isinstance(world, MedievalWorld) or not isinstance(engine_state, dict):
        raise SaveFormatError("Save file is missing valid world or engine state.")
    # Version 1 saves created before terrain elevation and wildlife existed remain readable.
    if not hasattr(world.map, "elevations"):
        world.map.elevations = {}
    if not hasattr(world, "wildlife"):
        world.wildlife = []
    engine = WorldEngine(world)
    try:
        engine.random = engine_state["random"]
        engine.events = engine_state["events"]
        engine._last_day = engine_state["last_day"]
        engine._last_year = engine_state["last_year"]
        engine.communication = engine_state["communication"]
    except KeyError as error:
        raise SaveFormatError(f"Save file is missing engine field: {error.args[0]}") from error
    if not isinstance(engine.random, random.Random):
        raise SaveFormatError("Saved engine random state is invalid.")
    return world, engine
