# Ships (micro:bit)

Two-player radio shooter for BBC micro:bit.

Both players run the same `main.py` and battle on their own 5x5 display.

## Setup

1. Flash `ships/main.py` to both micro:bits.
2. Keep devices near each other.
3. Power both and start moving immediately.

Radio group is `23` by default.

## Controls

- `Button A`: move left
- `Button B`: move right
- Shooting is automatic

## Rules

- Your ship is on the bottom row.
- Your shots travel upward.
- When your shot exits at the top, it is sent to the other player.
- Incoming shots appear at the top and move down.
- If an incoming shot reaches your ship column, you lose one life.
- If two shots collide (same cell or crossing paths), both disappear.
- Round ends with `WIN`, `LOSE`, or `DRAW` and resets automatically.

## Tuning

Useful constants in `ships/main.py`:

- `MAX_LIVES`
- `BULLET_STEP_MS`
- `AUTO_SHOOT_MS`
- `MOVE_REPEAT_MS`
- `STATE_SEND_MS`

Increase `BULLET_STEP_MS` to slow bullets, and increase `AUTO_SHOOT_MS` to reduce fire rate.
