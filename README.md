# THE SIMULATION

A small artificial-society project I'm building in Python.

The idea is simple to describe and difficult to get right: create a world with a few people in it, give each person needs and memories, and see what happens when they make decisions and interact. I want to understand the systems underneath it, not just make a convincing-looking demo.

This is an experiment, not a finished game or a claim that the agents are conscious.

## What is here right now

- A Python world simulation with terrain, resources, settlements and a small starting population.
- Citizen systems for needs, goals, personality, memory, decisions and relationships.
- A browser view for observing the world.
- Early dialogue events and visual speech bubbles.
- Some experiments and tests for checking parts of the behaviour.

A few things are still rough. The clock and movement need more end-to-end checking in the browser. Speech bubbles have been added in code, but I have not confirmed how they look on every device. Weather currently changes the presentation; it does not yet drive the wider ecology. Wildlife behaviour is limited too.

Please treat a feature as working only where the code and tests actually demonstrate it. A passing unit test is useful, but it is not the same as testing the whole simulation in a real browser.

## Run it locally

Python 3.10 or newer is required. The core simulation uses the standard library.

Start the browser server:

```bash
python -m world.web_server
```

Then open:

```text
http://127.0.0.1:8765
```

To run the command-line demo instead:

```bash
python -m world.demo
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Project layout

- `ai/` — citizen state and decision-making systems.
- `world/` — map, simulation rules, calendar, events and server.
- `web/` — browser-based observer.
- `tests/` — automated checks.
- `experiments/` — small experiments for specific behaviour.
- `research/` — design notes and investigation documents.

## A note on the research

Some research and implementation notes were written in concentrated development sessions, so the commit history is dense. They are working documents, not evidence that every idea has been implemented or independently validated. I use AI tools as part of my development workflow, but I still need to inspect the code, understand the decisions and verify the results. If something is broken, it belongs in the project notes as a limitation rather than being described as complete.

## What I want to work on next

1. Make the browser clock and citizen movement reliable.
2. Verify dialogue bubbles and make conversations easier to follow.
3. Connect weather and the environment to actual world rules.
4. Improve persistence so a hosted world can survive server restarts.
5. Keep testing behaviour before adding more complicated AI.

## Important limitation

These citizens are software agents. Their apparent independence comes from programmed state, rules, memory and interaction. That can be interesting to study, but it is not proof of subjective experience or human-like consciousness.

---

This project is being built in public, one system at a time. Expect experiments, revisions and unfinished edges.
