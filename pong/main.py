from microbit import *
import radio
import random

RADIO_GROUP = 23
MAX_LIVES = 3

STATE_SEND_MS = 120
BALL_STEP_MS = 220
MOVE_REPEAT_MS = 110
SERVE_DELAY_MS = 700
LOOP_SLEEP_MS = 20
HELLO_SEND_MS = 400

PADDLE_Y = 4
PADDLE_WIDTH = 3

round_id = 0
ball_id = 0
node_id = random.randint(1, 65535)
peer_id = None

my_lives = MAX_LIVES
enemy_lives = MAX_LIVES

paddle_x = 2
ball = None  # [x, y, dx, dy]

seen_enemy_ball_ids = []

last_state_send = 0
last_ball_step = 0
last_move = 0
paddle_dir = 0
serve_at = 0
serve_pending = True
hit_flash_until = 0
last_hello_send = 0


def clamp_x(value):
    if value < 0:
        return 0
    if value > 4:
        return 4
    return value


def clamp_paddle_center(value):
    if value < 1:
        return 1
    if value > 3:
        return 3
    return value


def to_int(value, default):
    try:
        return int(value)
    except:
        return default


def paddle_cells():
    left = paddle_x - 1
    center = paddle_x
    right = paddle_x + 1
    return left, center, right


def send_state():
    radio.send("P,%d,%d" % (round_id, my_lives))


def send_hello():
    radio.send("H,%d,%d" % (round_id, node_id))


def send_ball_transfer(sent_ball_id, x, dx):
    msg = "B,%d,%d,%d,%d" % (round_id, sent_ball_id, x, dx)
    radio.send(msg)
    radio.send(msg)


def send_miss(lives_left):
    msg = "M,%d,%d" % (round_id, lives_left)
    radio.send(msg)
    radio.send(msg)


def schedule_serve(now):
    global serve_at, serve_pending
    serve_at = now + SERVE_DELAY_MS + random.randint(0, 220)
    serve_pending = True


def am_server():
    if peer_id is None:
        return False
    if round_id % 2 == 0:
        return node_id > peer_id
    return node_id < peer_id


def serve_ball():
    global ball, serve_pending
    dx = random.choice([-1, 0, 1])
    ball = [paddle_x, 3, dx, -1]
    serve_pending = False


def reset_round():
    global my_lives, enemy_lives, paddle_x, ball, paddle_dir, serve_pending
    global seen_enemy_ball_ids, last_state_send, last_ball_step

    my_lives = MAX_LIVES
    enemy_lives = MAX_LIVES
    paddle_x = clamp_paddle_center(2)
    paddle_dir = 0
    ball = None
    serve_pending = True
    seen_enemy_ball_ids = []

    now = running_time()
    last_state_send = 0
    last_ball_step = now
    schedule_serve(now)


def sync_to_round(new_round):
    global round_id
    round_id = new_round
    reset_round()
    send_state()


def handle_message(msg):
    global enemy_lives, ball, peer_id, serve_pending

    parts = msg.split(",")
    if len(parts) < 2:
        return

    kind = parts[0]

    if kind == "H" and len(parts) == 3:
        r = to_int(parts[1], -1)
        nid = to_int(parts[2], -1)
        if r < 0 or nid < 0:
            return

        if r > round_id:
            sync_to_round(r)
        if r != round_id:
            return

        if nid != node_id:
            peer_id = nid
        return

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

    elif kind == "B" and len(parts) == 5:
        r = to_int(parts[1], -1)
        bid = to_int(parts[2], -1)
        x = to_int(parts[3], 2)
        dx = to_int(parts[4], 1)
        if r < 0 or bid < 0:
            return

        if r > round_id:
            sync_to_round(r)
        if r != round_id:
            return

        if bid in seen_enemy_ball_ids:
            return
        seen_enemy_ball_ids.append(bid)
        if len(seen_enemy_ball_ids) > 30:
            seen_enemy_ball_ids.pop(0)

        if dx < 0:
            dx = -1
        elif dx > 0:
            dx = 1
        else:
            dx = 0

        ball = [clamp_x(x), 0, dx, 1]
        serve_pending = False

    elif kind == "M" and len(parts) == 3:
        r = to_int(parts[1], -1)
        lives = to_int(parts[2], enemy_lives)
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
        schedule_serve(running_time())


def process_radio():
    msg = radio.receive()
    while msg:
        handle_message(msg)
        msg = radio.receive()


def update_movement(now):
    global paddle_x, last_move, paddle_dir

    paddle_dir = 0

    if now - last_move < MOVE_REPEAT_MS:
        return

    left = button_a.is_pressed()
    right = button_b.is_pressed()

    if left and not right:
        paddle_x = clamp_paddle_center(paddle_x - 1)
        paddle_dir = -1
        last_move = now
    elif right and not left:
        paddle_x = clamp_paddle_center(paddle_x + 1)
        paddle_dir = 1
        last_move = now


def step_ball(now):
    global ball, my_lives, hit_flash_until, ball_id

    if ball is None:
        return

    x = ball[0] + ball[2]
    y = ball[1] + ball[3]
    dx = ball[2]
    dy = ball[3]

    if x < 0:
        x = 0
        dx = 1
    elif x > 4:
        x = 4
        dx = -1

    if y < 0:
        ball_id += 1
        send_ball_transfer(ball_id, x, dx)
        ball = None
        return

    if y >= PADDLE_Y:
        left, center, right = paddle_cells()
        if x == left or x == center or x == right:
            dy = -1
            if x == left:
                dx = -1
            elif x == center:
                dx = 0
            elif x == right:
                dx = 1

            if paddle_dir < 0:
                dx = -1
            elif paddle_dir > 0:
                dx = 1

            y = 3
        else:
            my_lives -= 1
            hit_flash_until = now + 180
            ball = None
            send_miss(my_lives)
            schedule_serve(now)
            return

    ball = [x, y, dx, dy]


def maybe_serve(now):
    if (
        serve_pending
        and ball is None
        and now >= serve_at
        and my_lives > 0
        and enemy_lives > 0
        and am_server()
    ):
        serve_ball()


def draw(now):
    img = Image(5, 5)

    left, center, right = paddle_cells()
    paddle_brightness = 9
    if now < hit_flash_until:
        paddle_brightness = 4
    img.set_pixel(left, PADDLE_Y, paddle_brightness)
    img.set_pixel(center, PADDLE_Y, paddle_brightness)
    img.set_pixel(right, PADDLE_Y, paddle_brightness)

    if ball is not None:
        img.set_pixel(ball[0], ball[1], 7)
    elif peer_id is None:
        img.set_pixel(0, 0, 2)

    display.show(img)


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
send_hello()

while True:
    now = running_time()

    process_radio()
    update_movement(now)

    if now - last_ball_step >= BALL_STEP_MS:
        step_ball(now)
        last_ball_step = now

    maybe_serve(now)

    if now - last_hello_send >= HELLO_SEND_MS:
        send_hello()
        last_hello_send = now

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
