"""Serve the browser pixel-art observer and a live view of the simulation.

Run with: python -m world.web_server
Open: http://127.0.0.1:8765
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path\nimport os
from urllib.parse import unquote

from ai.models import NeedType
from world.models import Resource
from world.persistence import load_world, save_world
from world.scenario import create_founders_world

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
world, engine = create_founders_world()
event_cursor = 0


def snapshot():
    calendar = world.calendar
    tiles = []
    for y in range(world.map.height):
        for x in range(world.map.width):
            tile = world.map.tile_at(x, y)
            tiles.append({"x": x, "y": y, "terrain": tile.terrain.value,
                          "road": tile.road, "settlement": tile.settlement_id})
    settlements = []
    for s in world.settlements.values():
        settlements.append({"id": s.settlement_id, "name": s.name,
                            "kind": s.kind, "x": s.x, "y": s.y,
                            "population": s.population,
                            "grain": round(s.stock(Resource.GRAIN), 1),
                            "timber": round(s.stock(Resource.TIMBER), 1)})
    citizens = []
    for c in world.citizens.values():
        needs = c.agent.needs
        citizens.append({
            "id": c.citizen_id, "name": c.agent.name, "age": c.agent.age,
            "occupation": c.occupation,
            "settlement": world.settlements[c.settlement_id].name,
            "x": c.x, "y": c.y,
            "food": round(needs.satisfaction(NeedType.FOOD)),
            "social": round(needs.satisfaction(NeedType.SOCIAL)),
            "rest": round(needs.satisfaction(NeedType.REST)),
            "destination": c.destination_settlement_id,
        })
    events = [{"hour": e.world_hour % 24, "day": (e.world_hour // 24) + 1,
               "category": e.category, "description": e.description,\n               "index": len(engine.events) - len(engine.events[-35:]) + i}\n              for i, e in enumerate(engine.events[-35:])}
              for e in engine.events[-35:]]
    return {"world": world.name, "width": world.map.width,
            "height": world.map.height, "tiles": tiles,
            "settlements": settlements, "citizens": citizens,
            "year": calendar.year, "day": calendar.day, "hour": calendar.hour,
            "season": calendar.season, "events": events}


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
            self._send(200, json.dumps(snapshot()))
            return
        relative = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (WEB / relative).resolve()
        if WEB.resolve() not in target.parents or not target.is_file():
            self._send(404, "Not found", "text/plain; charset=utf-8")
            return
        content_type = {".html": "text/html; charset=utf-8",
                        ".css": "text/css; charset=utf-8",
                        ".js": "text/javascript; charset=utf-8"}.get(target.suffix, "application/octet-stream")
        self._send(200, target.read_bytes(), content_type)

    def do_POST(self):
        global world, engine
        path = self.path.split("?", 1)[0]
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        try:
            if path == "/api/tick":
                hours = int(payload.get("hours", 1))
                if not 1 <= hours <= 24:
                    raise ValueError("Advance between 1 and 24 hours.")
                engine.tick(hours)
                self._send(200, json.dumps(snapshot()))
            elif path == "/api/save":
                (ROOT / "saves").mkdir(exist_ok=True)\n                save_world(world, engine, str(ROOT / "saves" / "vale.json"))
                self._send(200, '{"saved":true}')
            elif path == "/api/load":
                world, engine = load_world(str(ROOT / "saves" / "vale.json"))
                self._send(200, json.dumps(snapshot()))
            else:
                self._send(404, '{"error":"Unknown endpoint"}')
        except (ValueError, OSError, KeyError) as error:
            self._send(400, json.dumps({"error": str(error)}))

    def log_message(self, format, *args):
        print("[web] " + format % args)


def main():
    server = ThreadingHTTPServer(("0.0.0.0", 8765), Handler)
    print("THE SIMULATION browser viewer: http://127.0.0.1:8765")
    print("Open this address in the same device's browser. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping web viewer.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
