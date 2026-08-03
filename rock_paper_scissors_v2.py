# picocalc-app: Rock Paper Scissors | Games | Classic Rock Paper Scissors game
"""
Rock Paper Scissors for ClockworkPi PicoCalc MicroPython.

Controls:
    R = Rock
    P = Paper
    S = Scissors
    Q / ESC = Quit

Uses the PicoCalc terminal keyboard interface used by the other
working PicoCalc MicroPython apps.
"""

import gc
import utime
import urandom
import picocalc

SCREEN_W = 320
SCREEN_H = 320

# Verified PicoCalc 16-color palette
BLACK      = 0
NAVY       = 1
DARK_GREEN = 2
TEAL       = 3
DARK_RED   = 4
PURPLE     = 5
BROWN      = 6
LIGHT_GRAY = 7
DARK_GRAY  = 8
RED        = 9
GREEN      = 10
YELLOW     = 11
BLUE       = 12
MAGENTA    = 13
CYAN       = 14
WHITE      = 15

KEY_ESC = b"\x1b\x1b"

MOVE_NAMES = {
    "r": "ROCK",
    "p": "PAPER",
    "s": "SCISSORS",
}


def random_move():
    n = urandom.getrandbits(8) % 3
    if n == 0:
        return "r"
    if n == 1:
        return "p"
    return "s"


class RockPaperScissors:
    def __init__(self):
        self.display = picocalc.display
        self.terminal = picocalc.terminal
        self.key_buffer = bytearray(12)

        self.wins = 0
        self.losses = 0
        self.ties = 0

        self.player_move = "---"
        self.computer_move = "---"
        self.result = "CHOOSE YOUR MOVE!"
        self.running = True

    def read_key(self):
        """Read raw keyboard bytes from PicoCalc terminal."""
        try:
            count = self.terminal.readinto(self.key_buffer)
        except Exception:
            return None

        if not count:
            return None

        return bytes(self.key_buffer[:count])

    def centered(self, text, y, color=WHITE):
        x = max(0, (SCREEN_W - len(text) * 8) // 2)
        self.display.text(text, x, y, color)

    def draw(self):
        d = self.display

        try:
            d.beginDraw()
        except Exception:
            pass

        d.fill(BLACK)

        # Header
        d.fill_rect(0, 0, 320, 44, BLUE)
        self.centered("ROCK PAPER SCISSORS", 10, WHITE)
        self.centered("PICOCALC EDITION", 26, CYAN)

        # Score panel
        d.rect(14, 55, 292, 40, DARK_GRAY)
        self.centered(
            "WINS %d   LOSSES %d   TIES %d"
            % (self.wins, self.losses, self.ties),
            71,
            WHITE,
        )

        # Match panel
        d.rect(14, 108, 292, 99, BLUE)

        self.centered("YOU", 119, CYAN)
        self.centered(self.player_move, 137, WHITE)

        self.centered("VS", 157, YELLOW)

        self.centered("PICO", 174, MAGENTA)
        self.centered(self.computer_move, 191, WHITE)

        # Result
        d.fill_rect(14, 219, 292, 38, NAVY)

        result_color = WHITE
        if self.result == "YOU WIN!":
            result_color = GREEN
        elif self.result == "YOU LOSE!":
            result_color = RED
        elif self.result == "IT'S A TIE!":
            result_color = YELLOW

        self.centered(self.result, 233, result_color)

        # Controls
        self.centered("R ROCK   P PAPER   S SCISSORS", 273, LIGHT_GRAY)
        self.centered("Q OR ESC - QUIT", 296, CYAN)

        d.show()

    def play(self, player):
        computer = random_move()

        self.player_move = MOVE_NAMES[player]
        self.computer_move = MOVE_NAMES[computer]

        if player == computer:
            self.ties += 1
            self.result = "IT'S A TIE!"

        elif (
            (player == "r" and computer == "s")
            or (player == "p" and computer == "r")
            or (player == "s" and computer == "p")
        ):
            self.wins += 1
            self.result = "YOU WIN!"

        else:
            self.losses += 1
            self.result = "YOU LOSE!"

        self.draw()

    def handle_key(self, data):
        if not data:
            return

        # Escape from PicoCalc terminal
        if data == KEY_ESC or data == b"\x1b":
            self.running = False
            return

        # A terminal read can occasionally contain more than one byte,
        # so inspect all bytes for the desired letter.
        lower = data.lower()

        if b"q" in lower:
            self.running = False
        elif b"r" in lower:
            self.play("r")
        elif b"p" in lower:
            self.play("p")
        elif b"s" in lower:
            self.play("s")

    def drain_keyboard(self):
        """Discard any key bytes left over from launching the app."""
        for _ in range(6):
            try:
                count = self.terminal.readinto(self.key_buffer)
            except Exception:
                break

            if not count:
                break

            utime.sleep_ms(10)

    def run(self):
        gc.collect()

        self.drain_keyboard()
        self.draw()

        while self.running:
            key = self.read_key()

            if key:
                self.handle_key(key)
                # Small debounce delay so one press does not count twice.
                utime.sleep_ms(140)

            utime.sleep_ms(20)

        # Clear the framebuffer before returning to the PicoCalc menu.
        try:
            self.display.beginDraw()
        except Exception:
            pass

        self.display.fill(BLACK)
        self.display.show()
        gc.collect()


RockPaperScissors().run()
