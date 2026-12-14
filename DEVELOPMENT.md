# Development notes

This file is a practical record of the project as it is being built. It is not a polished research paper, and it should not claim more than has actually been checked.

## 14 December 2026 — Browser observer and citizen dialogue

### What changed

- Added a browser-side speech-bubble renderer intended to show dialogue above the citizen who spoke.
- Connected dialogue events to the visual observer.
- Added a hosting adjustment so the web server reads the port supplied by a hosting platform.

### What still needs checking

- I have not confirmed the speech bubbles on a real phone/browser yet.
- The simulation clock and citizen movement have had reported problems. They should not be marked fixed until tested end to end.
- Hosting the server does not automatically make the world persistent. The current in-memory world can be lost when the process restarts.
- The weather system is not yet connected to citizen health, food production or wildlife survival.

### Why this note exists

A commit means code was changed; it does not mean the feature is finished. I want the repository to keep that distinction visible. When a feature is tested later, add the test command, environment and result here rather than rewriting this note to make the earlier work look more complete.

## How to add future entries

For each meaningful change, write down:

- The problem being worked on.
- What was changed.
- How it was tested (or say that it was not tested).
- What failed or remains uncertain.
- The next concrete step.

Keep entries short and factual. Do not invent dates, test results or development history.
