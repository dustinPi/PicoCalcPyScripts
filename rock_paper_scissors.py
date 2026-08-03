#picocalc-app: Rock Paper Scissors | Games | Classic Rock Paper Scissors game

import random
import time

# PicoCalc display / keyboard support
# This app tries the common PicoCalc MicroPython modules used by PicoCalc builds.
try:
    from picocalc import display, keyboard
except ImportError:
    display = None
    keyboard = None

# Your PicoCalc 16-color palette
BLACK = 0
NAVY = 1
DARK_GREEN = 2
TEAL = 3
DARK_RED = 4
PURPLE = 5
BROWN = 6
LIGHT_GRAY = 7
DARK_GRAY = 8
RED = 9
GREEN = 10
YELLOW = 11
BLUE = 12
MAGENTA = 13
CYAN = 14
WHITE = 15

SCREEN_W = 320
SCREEN_H = 320

wins = 0
losses = 0
ties = 0

player_move = ""
computer_move = ""
result_text = "Choose your move!"

MOVE_NAMES = {
    "r": "ROCK",
    "p": "PAPER",
    "s": "SCISSORS"
}

def fill(color):
    if display is None:
        return
    try:
        display.fill(color)
    except Exception:
        try:
            display.clear(color)
        except Exception:
            pass

def rect(x, y, w, h, color, filled=False):
    if display is None:
        return
    try:
        if filled:
            display.fill_rect(x, y, w, h, color)
        else:
            display.rect(x, y, w, h, color)
    except Exception:
        pass

def text(txt, x, y, color=WHITE):
    if display is None:
        return
    try:
        display.text(str(txt), x, y, color)
    except Exception:
        pass

def center_text(txt, y, color=WHITE):
    # PicoCalc's built-in font is commonly 8 px wide
    x = max(0, (SCREEN_W - len(str(txt)) * 8) // 2)
    text(txt, x, y, color)

def show():
    if display is None:
        return
    for method in ("show", "update", "refresh"):
        try:
            getattr(display, method)()
            return
        except Exception:
            pass

def draw_title():
    rect(0, 0, SCREEN_W, 42, NAVY, True)
    center_text("ROCK  PAPER  SCISSORS", 12, CYAN)
    center_text("PicoCalc Edition", 27, LIGHT_GRAY)

def draw_score():
    rect(12, 52, 296, 38, BLUE, False)
    score = "W:%d   L:%d   T:%d" % (wins, losses, ties)
    center_text(score, 67, WHITE)

def draw_round():
    rect(12, 100, 296, 104, DARK_GRAY, False)

    center_text("YOU", 112, CYAN)
    center_text(player_move if player_move else "---", 132, WHITE)

    center_text("VS", 151, YELLOW)

    center_text("PICO", 168, MAGENTA)
    center_text(computer_move if computer_move else "---", 188, WHITE)

def draw_result():
    rect(12, 214, 296, 38, NAVY, True)

    color = WHITE
    if result_text == "YOU WIN!":
        color = GREEN
    elif result_text == "YOU LOSE!":
        color = RED
    elif result_text == "IT'S A TIE!":
        color = YELLOW

    center_text(result_text, 228, color)

def draw_controls():
    center_text("[R] ROCK   [P] PAPER", 266, LIGHT_GRAY)
    center_text("[S] SCISSORS", 282, LIGHT_GRAY)
    center_text("[Q] QUIT", 300, CYAN)

def redraw():
    fill(BLACK)
    draw_title()
    draw_score()
    draw_round()
    draw_result()
    draw_controls()
    show()

def get_key():
    if keyboard is None:
        return None

    # Support a few common PicoCalc keyboard APIs.
    try:
        k = keyboard.get_key()
        if k:
            return k
    except Exception:
        pass

    try:
        k = keyboard.read()
        if k:
            return k
    except Exception:
        pass

    try:
        if keyboard.any():
            return keyboard.read()
    except Exception:
        pass

    return None

def normalize_key(k):
    if k is None:
        return None

    if isinstance(k, bytes):
        try:
            k = k.decode()
        except Exception:
            return None

    if isinstance(k, int):
        if 0 <= k <= 255:
            try:
                k = chr(k)
            except Exception:
                return None

    k = str(k).lower()

    # Some drivers return names such as KEY_R.
    if k.startswith("key_"):
        k = k[4:]

    if len(k) > 1:
        # Handle values like "'r'"
        if "r" == k[-1:]:
            return "r"
        if "p" == k[-1:]:
            return "p"
        if "s" == k[-1:]:
            return "s"
        if "q" == k[-1:]:
            return "q"

    return k[:1]

def play_round(move):
    global wins, losses, ties
    global player_move, computer_move, result_text

    computer = random.choice(("r", "p", "s"))

    player_move = MOVE_NAMES[move]
    computer_move = MOVE_NAMES[computer]

    if move == computer:
        ties += 1
        result_text = "IT'S A TIE!"

    elif (
        (move == "r" and computer == "s") or
        (move == "p" and computer == "r") or
        (move == "s" and computer == "p")
    ):
        wins += 1
        result_text = "YOU WIN!"

    else:
        losses += 1
        result_text = "YOU LOSE!"

    redraw()

def main():
    global result_text

    # Fallback console version if loaded outside the PicoCalc UI modules.
    if display is None or keyboard is None:
        print("ROCK, PAPER, SCISSORS")
        print("PicoCalc display or keyboard module not found.")
        print("Running console fallback.\n")

        cw = cl = ct = 0
        while True:
            print("%d Wins, %d Losses, %d Ties" % (cw, cl, ct))
            move = input("(r)ock, (p)aper, (s)cissors, (q)uit: ").lower()

            if move == "q":
                return
            if move not in ("r", "p", "s"):
                print("Type r, p, s, or q.")
                continue

            computer = random.choice(("r", "p", "s"))
            print("%s versus %s" % (MOVE_NAMES[move], MOVE_NAMES[computer]))

            if move == computer:
                ct += 1
                print("It is a tie!")
            elif (
                (move == "r" and computer == "s") or
                (move == "p" and computer == "r") or
                (move == "s" and computer == "p")
            ):
                cw += 1
                print("You win!")
            else:
                cl += 1
                print("You lose!")
        return

    redraw()

    while True:
        key = normalize_key(get_key())

        if key == "q":
            fill(BLACK)
            show()
            return

        if key in ("r", "p", "s"):
            play_round(key)
            time.sleep_ms(180)

        time.sleep_ms(20)

main()
