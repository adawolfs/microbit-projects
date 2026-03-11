# Pong (micro:bit)

Two-player Pong over radio for BBC micro:bit.

Both players run the same `main.py`. A single shared ball moves between devices.

## Setup

1. Flash `pong/main.py` to both micro:bits.
2. Keep devices near each other.
3. Start both devices.

Radio group is `23` by default.

## Controls

- `Button A`: move paddle left
- `Button B`: move paddle right

## Gameplay

- Paddle is on the bottom row.
- Ball bounces on left/right walls.
- When ball exits the top of your display, it transfers to the other player and appears at the top moving down.
- If you hit the ball with your paddle, it bounces upward back to the other player.
- Hit position on the 3-pixel paddle changes return angle:
  - left: up-left
  - center: straight up
  - right: up-right
- If you miss, you lose one life and a new rally is served.
- Round ends with `WIN`, `LOSE`, or `DRAW` and then resets.

## Sync Model

- One device is selected as the temporary server for serves.
- Handshake and round IDs are used to reduce double-spawn issues.
- Ball transfer and miss events are sent with lightweight radio messages.

## Tuning

Useful constants in `pong/main.py`:

- `MAX_LIVES`
- `BALL_STEP_MS`
- `SERVE_DELAY_MS`
- `MOVE_REPEAT_MS`
- `HELLO_SEND_MS`

Increase `BALL_STEP_MS` for slower gameplay; decrease for faster rallies.
