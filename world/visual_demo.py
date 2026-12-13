"""Optional lightweight Pygame renderer for THE SIMULATION.

Install the optional dependency with: pip install -r requirements-visual.txt
The simulation engine remains usable without Pygame or a graphical display.
"""
from __future__ import annotations

import argparse
import sys

from world.models import Resource, Terrain
from world.persistence import load_world, save_world
from world.scenario import create_founders_world


TERRAIN_COLORS = {
    Terrain.PLAINS: (174, 190, 126),
    Terrain.FOREST: (65, 105, 76),
    Terrain.HILLS: (151, 139, 104),
    Terrain.MOUNTAIN: (112, 112, 118),
    Terrain.RIVER: (91, 151, 190),
    Terrain.LAKE: (65, 124, 177),
    Terrain.MARSH: (126, 148, 116),
    Terrain.ROAD: (174, 151, 119),
}


def terrain_color(terrain: Terrain) -> tuple[int, int, int]:
    """Return a renderer-independent RGB colour for a terrain type."""
    return TERRAIN_COLORS[terrain]


def _wrapped_lines(text, font, width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and font.size(candidate)[0] > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [""]


def run_visual_preview(engine, hours: int = 120, tick_ms: int = 700,
                       save_path: str | None = None):
    """Open a 2D map, advance time gradually, and draw citizens' text bubbles."""
    if hours < 1 or tick_ms < 50:
        raise ValueError("Hours must be positive and tick_ms must be at least 50.")

    try:
        import pygame
    except ImportError as error:
        raise RuntimeError(
            "Pygame is optional. Install it with: pip install -r requirements-visual.txt"
        ) from error

    pygame.init()
    tile_size = 44
    margin = 24
    panel_width = 310
    map_width = engine.world.map.width * tile_size
    map_height = engine.world.map.height * tile_size
    header_height = 58
    try:
        screen = pygame.display.set_mode((
            map_width + panel_width + margin * 3,
            map_height + header_height + margin * 2,
        ))
    except pygame.error as error:
        pygame.quit()
        raise RuntimeError(
            "No graphical display is available. Use python -m world.demo "
            "or start a desktop/X11 session before opening the 2D preview."
        ) from error
    pygame.display.set_caption("THE SIMULATION — Vale of Alder")
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("arial", 23, bold=True)
    font = pygame.font.SysFont("arial", 15)
    small_font = pygame.font.SysFont("arial", 12)
    bubble_font = pygame.font.SysFont("arial", 13)
    paused = False
    running = True
    hours_elapsed = 0
    last_tick = pygame.time.get_ticks()
    last_events = []

    def draw_text(surface, text, x, y, color=(35, 39, 34), use_font=font):
        surface.blit(use_font.render(str(text), True, color), (x, y))

    while running:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_RIGHT and hours_elapsed < hours:
                    last_events = list(engine.tick(1))
                    hours_elapsed += 1
                    last_tick = now
                elif event.key == pygame.K_s and save_path:
                    save_world(engine.world, engine, save_path)

        if not paused and hours_elapsed < hours and now - last_tick >= tick_ms:
            last_events = list(engine.tick(1))
            hours_elapsed += 1
            last_tick = now
        if hours_elapsed >= hours:
            paused = True

        screen.fill((235, 232, 219))
        draw_text(screen, "THE SIMULATION", margin, 15, (42, 48, 40), title_font)
        calendar = engine.world.calendar
        draw_text(
            screen,
            f"{engine.world.name}  |  Year {calendar.year}, Day {calendar.day}, "
            f"{calendar.hour:02d}:00  |  {calendar.season.title()}",
            margin + 225, 23,
        )

        map_x, map_y = margin, margin + header_height
        for y in range(engine.world.map.height):
            for x in range(engine.world.map.width):
                tile = engine.world.map.tile_at(x, y)
                rect = pygame.Rect(
                    map_x + x * tile_size, map_y + y * tile_size,
                    tile_size, tile_size,
                )
                pygame.draw.rect(screen, terrain_color(tile.terrain), rect)
                pygame.draw.rect(screen, (80, 83, 72), rect, 1)
                if tile.road:
                    pygame.draw.line(
                        screen, (190, 169, 137),
                        (rect.left + 5, rect.centery),
                        (rect.right - 5, rect.centery), 5,
                    )
                if tile.settlement_id:
                    settlement = engine.world.settlements[tile.settlement_id]
                    pygame.draw.rect(screen, (220, 207, 168), rect.inflate(-7, -7))
                    pygame.draw.circle(screen, (83, 61, 43), rect.center, 7)
                    draw_text(screen, settlement.name[:11], rect.left - 2,
                              rect.bottom - 15, (30, 34, 29), small_font)

        citizen_positions = {}
        for citizen in engine.world.citizens.values():
            px = map_x + citizen.x * tile_size + tile_size // 2
            py = map_y + citizen.y * tile_size + tile_size // 2
            citizen_positions[citizen.citizen_id] = (px, py)
            pygame.draw.circle(screen, (54, 58, 83), (px, py), 9)
            pygame.draw.circle(screen, (245, 235, 207), (px, py), 9, 2)
            draw_text(screen, citizen.agent.name.split()[0], px - 20, py + 10,
                      (27, 31, 29), small_font)

        for bubble in engine.communication.bubbles.active(calendar.absolute_hour):
            position = citizen_positions.get(bubble.citizen_id)
            if position is None:
                continue
            lines = _wrapped_lines(bubble.text, bubble_font, 180)[:3]
            line_height = bubble_font.get_linesize()
            box_width = max(bubble_font.size(line)[0] for line in lines) + 16
            box_height = len(lines) * line_height + 12
            bx = max(map_x, min(position[0] - box_width // 2,
                                map_x + map_width - box_width))
            by = max(map_y, position[1] - box_height - 17)
            bubble_rect = pygame.Rect(bx, by, box_width, box_height)
            pygame.draw.rect(screen, (250, 249, 238), bubble_rect, border_radius=7)
            pygame.draw.rect(screen, (75, 77, 68), bubble_rect, 1, border_radius=7)
            for index, line in enumerate(lines):
                draw_text(screen, line, bx + 8, by + 6 + index * line_height,
                          (34, 37, 34), bubble_font)

        panel_x = map_x + map_width + 26
        panel_y = map_y
        pygame.draw.rect(
            screen, (222, 220, 207),
            pygame.Rect(panel_x - 12, panel_y - 8, panel_width, map_height + 16),
            border_radius=8,
        )
        draw_text(screen, "SETTLEMENTS", panel_x, panel_y, (48, 54, 45), title_font)
        y_cursor = panel_y + 34
        for settlement in engine.world.settlements.values():
            draw_text(screen, settlement.name, panel_x, y_cursor, (47, 54, 45))
            draw_text(
                screen,
                f"Pop. {settlement.population}  Grain {settlement.stock(Resource.GRAIN):.1f}",
                panel_x, y_cursor + 19, (75, 77, 68), small_font,
            )
            y_cursor += 43

        y_cursor += 4
        draw_text(screen, "CITIZENS", panel_x, y_cursor, (48, 54, 45), title_font)
        y_cursor += 32
        for citizen in engine.world.citizens.values():
            draw_text(screen, f"{citizen.agent.name} — {citizen.occupation}",
                      panel_x, y_cursor, (47, 54, 45), small_font)
            y_cursor += 19

        y_cursor += 5
        draw_text(screen, "RECENT EVENTS", panel_x, y_cursor, (48, 54, 45), title_font)
        y_cursor += 30
        for item in last_events[-3:]:
            lines = _wrapped_lines(item.description, small_font, panel_width - 38)
            for line in lines[:2]:
                draw_text(screen, line, panel_x, y_cursor, (65, 68, 60), small_font)
                y_cursor += 13
            y_cursor += 5
            if y_cursor > map_y + map_height - 40:
                break

        state = "PAUSED" if paused else "RUNNING"
        draw_text(
            screen,
            f"{state}  {hours_elapsed}/{hours} hours   SPACE pause   → step   S save   ESC exit",
            margin, map_y + map_height + 12, (45, 49, 42), small_font,
        )
        pygame.display.flip()
        clock.tick(30)

    if save_path:
        save_world(engine.world, engine, save_path)
    pygame.quit()


def main():
    parser = argparse.ArgumentParser(description="2D preview of The Vale of Alder")
    parser.add_argument("--hours", type=int, default=120)
    parser.add_argument("--tick-ms", type=int, default=700)
    parser.add_argument("--load", metavar="PATH")
    parser.add_argument("--save", metavar="PATH")
    args = parser.parse_args()

    if args.load:
        world, engine = load_world(args.load)
        print(f"Resumed {world.name} from {args.load}")
    else:
        world, engine = create_founders_world()
    try:
        run_visual_preview(engine, args.hours, args.tick_ms, args.save)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
