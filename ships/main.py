from microbit import *
import radio
import random

RADIO_GROUP = 23
MAX_LIVES = 3

STATE_SEND_MS = 120
BULLET_STEP_MS = 170
AUTO_SHOOT_MS = 900
MOVE_REPEAT_MS = 120
LOOP_SLEEP_MS = 20

SHIP_Y_ME = 4
OUTGOING_START_Y = 3
INCOMING_START_Y = 0

round_id = 0
shot_id = 0

my_x = 2
my_lives = MAX_LIVES
enemy_lives = MAX_LIVES

my_bullets = []      # [shot_id, x, y]
enemy_bullets = []   # [shot_id, x, y]
seen_enemy_shot_ids = []

last_state_send = 0
last_bullet_step = 0
last_move = 0
next_shot_at = 0
hit_flash_until = 0


def clamp_x(value):
    if value < 0:
        return 0
    if value > 4:
        return 4
    return value


def to_int(value, default):
    try:
        return int(value)
    except:
        return default


def send_state():
    radio.send("P,%d,%d" % (round_id, my_lives))


def send_shot(shot, x):
    msg = "S,%d,%d,%d" % (round_id, shot, x)
    radio.send(msg)
    radio.send(msg)  # resend once to reduce packet loss


def fire_shot():
    global shot_id
    shot_id += 1
    my_bullets.append([shot_id, my_x, OUTGOING_START_Y])


def reset_round():
    global my_x, my_lives, enemy_lives
    global my_bullets, enemy_bullets, seen_enemy_shot_ids
    global next_shot_at, last_bullet_step, last_state_send

    my_x = 2
    my_lives = MAX_LIVES
    enemy_lives = MAX_LIVES

    my_bullets = []
    enemy_bullets = []
    seen_enemy_shot_ids = []

    now = running_time()
    last_bullet_step = now
    last_state_send = 0
    next_shot_at = now + AUTO_SHOOT_MS + random.randint(0, 250)


def sync_to_round(new_round):
    global round_id
    round_id = new_round
    reset_round()
    send_state()


def handle_message(msg):
    global enemy_lives

    parts = msg.split(",")
    if len(parts) < 2:
        return

    kind = parts[0]

    if kind == "P" and len(parts) == 3:
        r = to_int(parts[1], -1)
        lives = to_int(parts[2], MAX_LIVES)
        if r < 0:
            return

        if r > round_id:
            sync_to_round(r)
        if r != round_id:
            return

        if lives < 0:
            lives = 0
        if lives > MAX_LIVES:
            lives = MAX_LIVES
        enemy_lives = lives

    elif kind == "S" and len(parts) == 4:
        r = to_int(parts[1], -1)
        sid = to_int(parts[2], -1)
        x = to_int(parts[3], 2)
        if r < 0 or sid < 0:
            return

        if r > round_id:
            sync_to_round(r)
        if r != round_id:
            return

        if sid in seen_enemy_shot_ids:
            return
        seen_enemy_shot_ids.append(sid)
        if len(seen_enemy_shot_ids) > 40:
            seen_enemy_shot_ids.pop(0)

        enemy_bullets.append([sid, clamp_x(x), INCOMING_START_Y])


def process_radio():
    msg = radio.receive()
    while msg:
        handle_message(msg)
        msg = radio.receive()


def update_movement(now):
    global my_x, last_move

    if now - last_move < MOVE_REPEAT_MS:
        return

    left = button_a.is_pressed()
    right = button_b.is_pressed()

    if left and not right:
        my_x = clamp_x(my_x - 1)
        last_move = now
    elif right and not left:
        my_x = clamp_x(my_x + 1)
        last_move = now


def step_bullets(now):
    global my_bullets, enemy_bullets, my_lives, hit_flash_until

    moved_my = []
    moved_my_paths = []
    for bullet in my_bullets:
        sid = bullet[0]
        x = bullet[1]
        old_y = bullet[2]
        new_y = bullet[2] - 1
        if new_y < 0:
            send_shot(sid, x)
        else:
            moved_my.append([sid, x, new_y])
            moved_my_paths.append([sid, x, old_y, new_y])

    moved_enemy = []
    moved_enemy_paths = []
    for bullet in enemy_bullets:
        sid = bullet[0]
        x = bullet[1]
        old_y = bullet[2]
        new_y = bullet[2] + 1
        if new_y <= 4:
            moved_enemy.append([sid, x, new_y])
            moved_enemy_paths.append([sid, x, old_y, new_y])

    collided_my = []
    collided_enemy = []

    for my_bullet in moved_my:
        for enemy_bullet in moved_enemy:
            if my_bullet[1] == enemy_bullet[1] and my_bullet[2] == enemy_bullet[2]:
                collided_my.append(my_bullet[0])
                collided_enemy.append(enemy_bullet[0])

    for my_path in moved_my_paths:
        for enemy_path in moved_enemy_paths:
            if my_path[1] != enemy_path[1]:
                continue
            if my_path[2] == enemy_path[3] and my_path[3] == enemy_path[2]:
                collided_my.append(my_path[0])
                collided_enemy.append(enemy_path[0])

    after_collision_my = []
    for bullet in moved_my:
        if bullet[0] not in collided_my:
            after_collision_my.append(bullet)

    after_collision_enemy = []
    for bullet in moved_enemy:
        if bullet[0] not in collided_enemy:
            after_collision_enemy.append(bullet)

    final_enemy = []
    for bullet in after_collision_enemy:
        x = bullet[1]
        y = bullet[2]
        if y == SHIP_Y_ME and x == my_x:
            if my_lives > 0:
                my_lives -= 1
                hit_flash_until = now + 150
            continue
        final_enemy.append(bullet)

    my_bullets = after_collision_my
    enemy_bullets = final_enemy


def draw(now):
    img = Image(5, 5)

    for bullet in my_bullets:
        x = bullet[1]
        y = bullet[2]
        if 0 <= y <= 4 and img.get_pixel(x, y) < 7:
            img.set_pixel(x, y, 7)

    for bullet in enemy_bullets:
        x = bullet[1]
        y = bullet[2]
        if 0 <= y <= 4 and img.get_pixel(x, y) < 6:
            img.set_pixel(x, y, 6)

    ship_brightness = 9
    if now < hit_flash_until:
        ship_brightness = 4

    if img.get_pixel(my_x, SHIP_Y_ME) < ship_brightness:
        img.set_pixel(my_x, SHIP_Y_ME, ship_brightness)

    display.show(img)


def maybe_shoot(now):
    global next_shot_at
    if now >= next_shot_at:
        fire_shot()
        next_shot_at = now + AUTO_SHOOT_MS + random.randint(0, 250)


def start_new_round(message):
    global round_id

    for _ in range(3):
        send_state()
        sleep(15)

    display.scroll(message, delay=70, wait=True)

    round_id += 1
    reset_round()

    for _ in range(4):
        send_state()
        sleep(15)


radio.on()
radio.config(group=RADIO_GROUP, power=7)

display.show(Image.HAPPY)
sleep(400)

reset_round()
send_state()

while True:
    now = running_time()

    process_radio()
    update_movement(now)

    if now - last_bullet_step >= BULLET_STEP_MS:
        step_bullets(now)
        last_bullet_step = now

    maybe_shoot(now)

    if now - last_state_send >= STATE_SEND_MS:
        send_state()
        last_state_send = now

    if my_lives <= 0 and enemy_lives <= 0:
        start_new_round("DRAW")
    elif my_lives <= 0:
        start_new_round("LOSE")
    elif enemy_lives <= 0:
        start_new_round("WIN")

    draw(now)
    sleep(LOOP_SLEEP_MS)
