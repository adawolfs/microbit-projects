# micro:bit Projects

A collection of MicroPython projects for BBC micro:bit.

This repository focuses on small, practical projects you can flash and run quickly, especially multiplayer projects that use built-in radio communication.

## Requirements

- 2 BBC micro:bits (v1 or v2)
- USB cables for flashing
- Python editor for micro:bit (Mu, Thonny, or Micro:bit Python Editor)

## Quick Start

1. Connect both micro:bits to your computer.
2. Choose a project directory (for example `ships/` or `pong/`).
3. Open that project's `main.py`.
4. Flash to one or both devices depending on the project.
5. Read the project-specific README for controls and behavior.

Most multiplayer projects use radio group `23` by default.

## Repository Layout

- `ships/` - radio shooter game
- `pong/` - radio pong game

Each project directory contains its own README with specific setup and gameplay rules.

## Development Notes

- Code targets MicroPython for micro:bit.
- On desktop tooling, unresolved import warnings for `microbit` / `radio` are expected.
- Tuning values (speed, delays, lives) are defined as constants at the top of each `main.py`.

## Troubleshooting

- Re-flash both devices if behavior seems out of sync.
- Ensure both devices run the same project and same code version.
- Keep devices close together and avoid radio interference.
- Confirm radio group values match when running multiplayer projects.

## Included Projects

- `ships` - fast duel shooter with automatic fire
- `pong` - two-player pong with shared ball transfer

See `ships/README.md` and `pong/README.md` for full details.
