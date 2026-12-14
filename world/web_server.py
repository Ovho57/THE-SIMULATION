"""Serve the browser pixel-art observer and live simulation state.

Run with: python -m world.web_server
Open: http://127.0.0.1:8765
"""
from __future__ import annotations

import json
import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import RLock
from pathlib import Path
from urllib.parse import unquote

from ai.models import NeedType
from world.models import Resource
from world.persistence import load_world, save_world
from world.climate import WEATHER_TYPES, natural_weather
from world.scenario import create_origin_world

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
world, engine = create_origin_world()
weather_override: str | None = None
world_lock = RLock()


def _temperature(season: str, weather: str, hour: int) -> float:
    """Simple local outdoor temperature model for the current season and weather."""
    seasonal = {"spring": 18.0, "summer": 26.0, "autumn": 19.0, "winter": 8.0}
    weather_adjustment = {
        "fair": 0.0, "cloudy": -1.0, "rain": -3.0,
        "storm": -4.0, "snow": -8.0, "drought": 3.0, "harmattan": 2.0,
    }
    daily_cycle = 4.0 * math.cos((hour - 14) * math.pi / 12)
    return seasonal.get(season, 18.0) + weather_adjustment.get(weather.lower(), 0.0) + daily_cycle


def snapshot():
    calendar = world.calendar
    weather = weather_override or natural_weather(calendar.season, calendar.day)
    tiles = []
    for y in range(world.map.height):
        for x in range(world.map.width):
            tile = world.map.tile_at(x, y)
            deposits = world.map.resources.get((x, y), {})
            tiles.append({"x": x, "y": y, "terrain": tile.terrain.value,
                          "road": tile.road, "settlement": tile.settlement_id,
                          "elevation": world.map.elevations.get((x, y), 0.0),
                          "resources": {resource.value: round(amount, 2)
                                       for resource, amount in deposits.items() if amount > 0}})
    settlements = []
    for settlement in world.settlements.values():
        settlements.append({
            "id": settlement.settlement_id, "name": settlement.name,
            "kind": settlement.kind, "x": settlement.x, "y": settlement.y,
            "population": settlement.population,
            "food": round(settlement.stock(Resource.FOOD) if Resource.FOOD in settlement.stores else settlement.stock(Resource.GRAIN), 1),
            "timber": round(settlement.stock(Resource.TIMBER), 1),
            "stone": round(settlement.stock(Resource.STONE), 1),
            "storage_used": round(sum(settlement.stores.values()), 1),
            "storage_capacity": settlement.storage_capacity,
            "buildings": dict(settlement.buildings),
            "farm_plots": [dict(plot) for plot in settlement.farm_plots],
        })
    citizens = []
    for citizen in world.citizens.values():
        needs = citizen.agent.needs
        citizens.append({
            "id": citizen.citizen_id, "name": citizen.agent.name,
            "gender": citizen.gender,
            "age": citizen.agent.age, "occupation": citizen.occupation,
            "settlement": world.settlements[citizen.settlement_id].name,
            "x": citizen.x, "y": citizen.y,
            "food": round(needs.satisfaction(NeedType.FOOD)),
            "thirst": round(needs.satisfaction(NeedType.THIRST)),
            "social": round(needs.satisfaction(NeedType.SOCIAL)),
            "rest": round(needs.satisfaction(NeedType.REST)),
            "destination": citizen.destination_settlement_id,
            "activity_target": list(citizen.activity_target) if citizen.activity_target else None,
            "inventory": {resource.value: round(amount, 2)
                          for resource, amount in citizen.inventory.items() if amount > 0},
            "tools": dict(citizen.tools),
            "mind": {
                "goals": list(citizen.agent.status()["goals"]),
                "emotions": dict(citizen.agent.status()["emotions"]),
                "memory_count": citizen.agent.status()["memory_count"],
                "last_action": (citizen.agent.last_decision.action.name
                                if citizen.agent.last_decision else None),
                "decision_reasoning": (list(citizen.agent.last_decision.reasoning)
                                       if citizen.agent.last_decision else []),
            },
        })
    wildlife = [{ "id": animal.creature_id, "species": animal.species,
                  "x": animal.x, "y": animal.y, "hunger": round(animal.hunger),
                  "thirst": round(animal.thirst), "energy": round(animal.energy),
                  "herd": animal.herd_id } for animal in world.wildlife]
    first_index = max(0, len(engine.events) - 35)
    events = [
        {"hour": event.world_hour % 24,
         "day": (event.world_hour // 24) + 1,
         "category": event.category, "description": event.description,
         "index": first_index + index}
        for index, event in enumerate(engine.events[first_index:])
    ]
    return {
        "world": world.name, "width": world.map.width,
        "height": world.map.height, "tiles": tiles,
        "settlements": settlements, "citizens": citizens, "wildlife": wildlife,
        "year": calendar.year, "day": calendar.day, "hour": calendar.hour, "minute": calendar.minute,
        "season": calendar.season, "weather": weather,
        "weather_mode": "god" if weather_override else "natural",
        "weather_options": list(WEATHER_TYPES),
        "temperature_c": round(_temperature(calendar.season, weather, calendar.hour), 1),
        "events": events,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = unquote(self.path.split("?", 1)[0])
        if path == "/api/state":
            with world_lock:
                body = json.dumps(snapshot())
            self._send(200, body)
            return
        relative = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (WEB / relative).resolve()
        if WEB.resolve() not in target.parents or not target.is_file():
            self._send(404, "Not found", "text/plain; charset=utf-8")
            return
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
        }.get(target.suffix, "application/octet-stream")
        self._send(200, target.read_bytes(), content_type)

    def do_POST(self):
        global world, engine, weather_override
        path = self.path.split("?", 1)[0]
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > 65536:
                raise ValueError("Request body is too large.")
            payload = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object.")
            if path == "/api/tick":
                minutes = int(payload.get("minutes", 1))
                if not 1 <= minutes <= 60:
                    raise ValueError("Advance between 1 and 60 minutes.")
                with world_lock:
                    engine.tick(minutes=minutes)
                    body = json.dumps(snapshot())
                self._send(200, body)
            elif path == "/api/god/weather":
                requested = str(payload.get("weather", "natural")).lower()
                with world_lock:
                    if requested == "natural":
                        weather_override = None
                    elif requested in WEATHER_TYPES:
                        weather_override = requested
                    else:
                        raise ValueError("Choose a supported weather condition.")
                    body = json.dumps(snapshot())
                self._send(200, body)
            elif path == "/api/save":
                (ROOT / "saves").mkdir(exist_ok=True)
                save_world(world, engine, str(ROOT / "saves" / "vale.json"))
                self._send(200, '{"saved":true}')
            elif path == "/api/load":
                world, engine = load_world(str(ROOT / "saves" / "vale.json"))
                weather_override = None
                self._send(200, json.dumps(snapshot()))
            else:
                self._send(404, '{"error":"Unknown endpoint"}')
        except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
            self._send(400, json.dumps({"error": str(error)}))
        except Exception as error:
            import traceback
            traceback.print_exc()
            self._send(500, json.dumps({"error": f"Simulation tick failed: {type(error).__name__}: {error}"}))

    def log_message(self, format, *args):
        print("[web] " + format % args)


def main():
    port = int(os.environ.get("PORT", "8765"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"THE SIMULATION browser viewer listening on port {port}")
    print("Open this address in the same device's browser. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping web viewer.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
