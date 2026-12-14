import readline
import os
import platform
import subprocess
import rlcompleter
import sys
import time
import threading
from collections import deque
from colorama import Fore, Style, init


init()

class QuitModule(Exception):
    pass

bomb_end_time = None
bomb_timer_start = None
timer_running = False
timer_thread = None
strikes = 0
MAX_STRIKES = 3
keypad_reference_open = False
morse_reference_open = False
input_active = False

COMMAND_LIST = [
    "wires",
    "button",
    "simon",
    "who",
    "memory",
    "morse",
    "keypad",
    "maze",
    "complicated",
    "sequences",
    "passwords",
    "info",
    "reset",
    "help",
    "exit"
]

MORSE_TABLE = {
    ".-":"a","-...":"b","-.-.":"c","-..":"d",".":"e",
    "..-.":"f","--.":"g","....":"h","..":"i",".---":"j",
    "-.-":"k",".-..":"l","--":"m","-.":"n","---":"o",
    ".--.":"p","--.-":"q",".-.":"r","...":"s","-":"t",
    "..-":"u","...-":"v",".--":"w","-..-":"x","-.--":"y",
    "--..":"z"
}

def completer(text, state):
    options = [cmd for cmd in COMMAND_LIST if cmd.startswith(text)]

    if state < len(options):
        return options[state]

    return None

readline.set_completer(completer)
readline.parse_and_bind("tab: complete")
readline.parse_and_bind("set editing-mode emacs")

def get_input(prompt):
    global input_active

    input_active = True
    value = input(prompt).strip().lower()
    input_active = False

    if value in ("q", "quit", "exit"):
        raise QuitModule

    return value
def start_screen():
    print(Fore.RED + r"""
██╗  ██╗████████╗ █████╗ ███╗   ██╗███████╗
██║ ██╔╝╚══██╔══╝██╔══██╗████╗  ██║██╔════╝
█████╔╝    ██║   ███████║██╔██╗ ██║█████╗
██╔═██╗    ██║   ██╔══██║██║╚██╗██║██╔══╝
██║  ██╗   ██║   ██║  ██║██║ ╚████║███████╗
╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝
""" + Style.RESET_ALL)

    print(Fore.YELLOW + "KEEP TALKING AND NOBODY EXPLODES" + Style.RESET_ALL)
    print(Fore.CYAN + "\nKTANE CLI TOOLKIT\n" + Style.RESET_ALL)
    print("Type 'start' to begin bomb setup")
    print("Type 'exit' to quit\n")

def solution(text):
    print(Fore.LIGHTGREEN_EX + text + Style.RESET_ALL)

def warning(text):
    print(Fore.YELLOW + text + Style.RESET_ALL)

def error(text):
    print(Fore.RED + text + Style.RESET_ALL)

def decode_morse(morse_string):

    letters = morse_string.split()

    decoded = ""

    for symbol in letters:
        decoded += MORSE_TABLE.get(symbol, "?")

    return decoded

def get_input(prompt):
    value = input(prompt).strip().lower()

    if value in ("q", "quit", "exit"):
        raise QuitModule

    return value

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def start_timer(minutes=5):
    global bomb_end_time, timer_running, timer_thread

    if timer_running:
        print("\nTimer already running.")
        return

    bomb_end_time = time.time() + minutes * 60
    timer_running = True

    timer_thread = threading.Thread(target=timer_loop, daemon=True)
    timer_thread.start()

    print(f"\nBomb timer started ({minutes} minutes).")

def stop_timer():
    global timer_running

    if not timer_running:
        print("\nTimer not running.")
        return

    timer_running = False
    print("\nBomb timer stopped.")

def timer_loop():
    global timer_running

    while timer_running:

        if not input_active:
            draw_header()

        remaining = int(bomb_end_time - time.time())

        if remaining <= 0:
            timer_running = False

        time.sleep(1)

def add_strike():
    global strikes

    strikes += 1
    warning(f"\nStrike added ({strikes}/{MAX_STRIKES})")

def draw_header():

    # move cursor to top
    print("\033[H", end="")

    # clear header area
    for _ in range(4):
        print("\033[K")

    # move back to top again
    print("\033[H", end="")

    if bomb_end_time is None:
        time_display = "---"
        timer_color = Fore.GREEN
    else:
        remaining = max(0, int(bomb_end_time - time.time()))

        minutes = remaining // 60
        seconds = remaining % 60
        time_display = f"{minutes}:{seconds:02d}"

        if remaining <= 30:
            timer_color = Fore.RED
        elif remaining <= 90:
            timer_color = Fore.YELLOW
        else:
            timer_color = Fore.GREEN

    header = [
        Fore.CYAN + "=====================================" + Style.RESET_ALL,
        Fore.CYAN + "KTANE DEFUSAL TERMINAL" + Style.RESET_ALL,
        timer_color + f"[TIME {time_display} | STRIKES {strikes}/{MAX_STRIKES}]" + Style.RESET_ALL,
        Fore.CYAN + "=====================================" + Style.RESET_ALL
    ]

    for line in header:
        print(line.ljust(50))

def status():

    if timer_running and bomb_end_time:

        remaining = int(bomb_end_time - time.time())

        if remaining < 0:
            remaining = 0

        minutes = remaining // 60
        seconds = remaining % 60

        print(f"Time remaining: {minutes}:{seconds:02d}")

    else:
        print("Timer not running.")

    print(f"Strikes: {strikes}/{MAX_STRIKES}")

def ask(question):
    while True:
        ans = get_input(f"{question} (y/n): ")

        if ans in ("y","yes"):
            return True
        if ans in ("n","no"):
            return False

        print("Please enter y or n.")

def ask_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            value = int(get_input(prompt))

            if min_val is not None and value < min_val:
                print(f"Enter a number >= {min_val}")
                continue

            if max_val is not None and value > max_val:
                print(f"Enter a number <= {max_val}")
                continue

            return value

        except ValueError:
            print("Please enter a valid number.")

def ask_choice(prompt, choices):
    choices = [c.lower() for c in choices]

    while True:
        value = get_input(prompt)

        if value in choices:
            return value

        print("Valid options:", ", ".join(choices))

def ask_letters(prompt):
    while True:
        value = get_input(prompt)

        if value.isalpha():
            return value

        print("Enter letters only.")

def ask_float(prompt, min_val=None, max_val=None):
    while True:
        try:
            value = float(get_input(prompt))

            if min_val is not None and value < min_val:
                print(f"Enter a number >= {min_val}")
                continue

            if max_val is not None and value > max_val:
                print(f"Enter a number <= {max_val}")
                continue

            return value

        except ValueError:
            print("Please enter a valid number.")

def bomb_setup():
    print("\n=== BOMB SETUP ===")

    minutes = ask_float("Bomb timer minutes: ", 0.1, 60)

    start_timer(minutes)

    serial = input("Enter serial number: ").strip().upper()

    last_digit = None
    for c in reversed(serial):
        if c.isdigit():
            last_digit = int(c)
            break

    if last_digit is None:
        print("Warning: No digit found in serial number.")
        last_digit = 0

    bomb = {
        "serial": serial,
        "serial_odd": last_digit % 2 == 1,
        "serial_even": last_digit % 2 == 0,
        "serial_vowel": any(v in serial.lower() for v in "aeiou"),
        "batteries": ask_int("Number of batteries: ", 0, 10),
        "parallel": ask("Does the bomb have a PARALLEL port"),
        "frk": ask("Is there a lit FRK indicator"),
        "car": ask("Is there a lit CAR indicator")
    }

    return bomb

def wires_module(bomb):
    print("\n=== KTANE WIRES SOLVER ===")

    wires = ask_int("How many wires (3-6)? ", 3, 6)

    if wires == 3:
        if not ask("Are there any red wires"):
            solution("👉 Cut the SECOND wire")
        elif ask("Is the LAST wire white"):
            solution("👉 Cut the LAST wire")
        elif ask("Is there more than ONE blue wire"):
            solution("👉 Cut the LAST blue wire")
        else:
            solution("👉 Cut the LAST wire")

    elif wires == 4:
        if ask("Is there more than ONE red wire") and bomb["serial_odd"]:
            solution("👉 Cut the LAST red wire")
        elif ask("Is the LAST wire yellow") and not ask("Are there ANY red wires"):
            solution("👉 Cut the FIRST wire")
        elif ask("Is there EXACTLY one blue wire"):
            solution("👉 Cut the FIRST wire")
        elif ask("Is there more than ONE yellow wire"):
            solution("👉 Cut the LAST wire")
        else:
            solution("👉 Cut the SECOND wire")

    elif wires == 5:
        if ask("Is the LAST wire black") and bomb["serial_odd"]:
            solution("👉 Cut the FOURTH wire")
        elif ask("Is there EXACTLY one red wire") and ask("Is there more than ONE yellow wire"):
            solution("👉 Cut the FIRST wire")
        elif not ask("Are there ANY black wires"):
            solution("👉 Cut the SECOND wire")
        else:
            solution("👉 Cut the FIRST wire")

    elif wires == 6:
        if not ask("Are there ANY yellow wires") and bomb["serial_odd"]:
            solution("👉 Cut the THIRD wire")
        elif ask("Is there EXACTLY one yellow wire") and ask("Is there more than ONE white wire"):
            solution("👉 Cut the FOURTH wire")
        elif not ask("Are there ANY red wires"):
            solution("👉 Cut the LAST wire")
        else:
            solution("👉 Cut the FOURTH wire")

def button_module(bomb):
    print("\n=== KTANE BUTTON SOLVER ===")

    color = ask_choice("Button color: ", ["red", "blue", "yellow", "white"])
    text = ask_choice("Button text: ", ["abort", "detonate", "hold", "press"])

    # Rule 1
    if color == "blue" and text == "abort":
        hold_button()
        return

    # Rule 2
    if bomb["batteries"] > 1 and text == "detonate":
        solution("👉 PRESS and immediately RELEASE")
        return

    # Rule 3
    if color == "white" and bomb["car"]:
        hold_button()
        return

    # Rule 4
    if bomb["batteries"] > 2 and bomb["frk"]:
        solution("👉 PRESS and immediately RELEASE")
        return

    # Rule 5
    if color == "yellow":
        hold_button()
        return

    # Rule 6
    if color == "red" and text == "hold":
        solution("👉 PRESS and immediately RELEASE")
        return

    # Rule 7 (default)
    hold_button()

def hold_button():
    print("\nHold the button. What color strip appears?")

    strip = input("Strip color: ").lower()

    if strip == "blue":
        solution("👉 Release when timer has a 4")
    elif strip == "white":
        solution("👉 Release when timer has a 1")
    elif strip == "yellow":
        solution("👉 Release when timer has a 5")
    else:
        solution("👉 Release when timer has a 1")

def release_strip():
    print("\n--- Strip Color ---")

    if ask("Is the strip BLUE"):
        solution("👉 Release when the timer has a 4")
    elif ask("Is the strip WHITE"):
        solution("👉 Release when the timer has a 1")
    elif ask("Is the strip YELLOW"):
        solution("👉 Release when the timer has a 5")
    else:
        solution("👉 Release when the timer has a 1")

def simon_says_module(bomb):
    global strikes

    print("\n=== KTANE SIMON SAYS SOLVER ===")

    current_strikes = min(strikes,2)
    print(f"Current strikes: {current_strikes}")

    flash = ask_choice(
        "Flash color (red/blue/green/yellow): ",
        ["red", "blue", "green", "yellow"]
    )

    if bomb["serial_vowel"]:
        table = [
            {"red":"blue", "blue":"red", "green":"yellow", "yellow":"green"},
            {"red":"yellow", "blue":"green", "green":"blue", "yellow":"red"},
            {"red":"green", "blue":"red", "green":"yellow", "yellow":"blue"}
        ]
    else:
        table = [
            {"red":"blue", "blue":"yellow", "green":"green", "yellow":"red"},
            {"red":"red", "blue":"blue", "green":"yellow", "yellow":"green"},
            {"red":"yellow", "blue":"green", "green":"blue", "yellow":"red"}
        ]

    result = table[strikes][flash]

    solution(f"\n👉 Press {result.upper()}")

def whos_on_first():
    print("\n=== KTANE WHO'S ON FIRST SOLVER ===")

    display = get_input("Enter the display word: ")

    step1 = {
        "yes": "middle-left",
        "first": "top-right",
        "display": "bottom-right",
        "okay": "top-right",
        "says": "bottom-right",
        "nothing": "middle-left",
        "blank": "middle-right",
        "no": "bottom-right",
        "led": "middle-left",
        "lead": "bottom-right",
        "read": "middle-right",
        "red": "middle-right",
        "reed": "bottom-left",
        "leed": "bottom-left",
        "hold on": "bottom-right",
        "you": "middle-right",
        "you are": "bottom-right",
        "your": "middle-right",
        "you're": "middle-right",
        "ur": "top-left",
        "there": "bottom-right",
        "they're": "bottom-left",
        "their": "middle-right",
        "they are": "middle-left",
        "see": "bottom-right",
        "cee": "bottom-right"
    }

    pos = step1.get(display)

    if not pos:
        error("Unknown display word.")
        return

    solution(f"\n👉 Read the button in position: {pos.upper()}")

    label = get_input("Enter the label of that button: ")

    step2 = {

        "blank": ["wait", "right", "okay", "middle", "blank", "press", "ready", "nothing", "no", "what", "left", "uhhh",
                  "yes", "first"],
        "done": ["sure", "uh huh", "next", "what?", "your", "ur", "you're", "hold", "like", "you", "u", "you are",
                 "uh uh", "done"],
        "first": ["left", "okay", "yes", "middle", "no", "right", "nothing", "uhhh", "wait", "ready", "blank", "what",
                  "press", "first"],
        "hold": ["you are", "u", "done", "uh uh", "you", "ur", "sure", "what?", "you're", "next", "hold", "uh huh",
                 "your", "like"],
        "left": ["right", "left", "first", "no", "middle", "yes", "blank", "what", "uhhh", "wait", "press", "ready",
                 "okay", "nothing"],
        "like": ["you're", "next", "u", "ur", "hold", "done", "uh uh", "what?", "uh huh", "you", "like", "sure",
                 "you are", "your"],
        "middle": ["blank", "ready", "okay", "what", "nothing", "press", "no", "wait", "left", "middle", "right",
                   "first", "uhhh", "yes"],
        "next": ["what?", "uh huh", "uh uh", "your", "hold", "sure", "next", "like", "done", "you are", "ur", "you're",
                 "u", "you"],
        "no": ["blank", "uhhh", "wait", "first", "what", "ready", "right", "yes", "nothing", "left", "press", "okay",
               "no", "middle"],
        "nothing": ["uhhh", "right", "okay", "middle", "yes", "blank", "no", "press", "left", "what", "wait", "first",
                    "nothing", "ready"],
        "okay": ["middle", "no", "first", "yes", "uhhh", "nothing", "wait", "okay", "left", "ready", "blank", "press",
                 "what", "right"],
        "press": ["right", "middle", "yes", "ready", "press", "okay", "nothing", "uhhh", "blank", "left", "first",
                  "what", "no", "wait"],
        "ready": ["yes", "okay", "what", "middle", "left", "press", "right", "blank", "ready", "no", "first", "uhhh",
                  "nothing", "wait"],
        "right": ["yes", "nothing", "ready", "press", "no", "wait", "what", "right", "middle", "left", "uhhh", "blank",
                  "okay", "first"],
        "sure": ["you are", "done", "like", "you're", "you", "hold", "uh huh", "ur", "sure", "u", "what?", "next",
                 "your", "uh uh"],
        "u": ["uh huh", "sure", "next", "what?", "you're", "ur", "uh uh", "done", "u", "you", "like", "hold", "you are",
              "your"],
        "uh huh": ["uh huh", "your", "you are", "you", "done", "hold", "uh uh", "next", "sure", "like", "you're", "ur",
                   "u", "what?"],
        "uh uh": ["ur", "u", "you are", "you're", "next", "uh uh", "done", "you", "uh huh", "like", "your", "sure",
                  "hold", "what?"],
        "uhhh": ["ready", "nothing", "left", "what", "okay", "yes", "right", "no", "press", "blank", "uhhh", "middle",
                 "wait", "first"],
        "ur": ["done", "u", "ur", "uh huh", "what?", "sure", "your", "hold", "you're", "like", "next", "uh uh",
               "you are", "you"],
        "wait": ["uhhh", "no", "blank", "okay", "yes", "left", "first", "press", "what", "wait", "nothing", "ready",
                 "right", "middle"],
        "what": ["uhhh", "what", "left", "nothing", "ready", "blank", "middle", "no", "okay", "first", "wait", "yes",
                 "press", "right"],
        "what?": ["you", "hold", "you're", "your", "u", "done", "uh uh", "like", "you are", "uh huh", "ur", "next",
                  "what?", "sure"],
        "yes": ["okay", "right", "uhhh", "middle", "first", "what", "press", "ready", "nothing", "yes", "left", "blank",
                "no", "wait"],
        "you": ["sure", "you are", "your", "you're", "next", "uh huh", "ur", "hold", "what?", "you", "uh uh", "like",
                "done", "u"],
        "you are": ["your", "next", "like", "uh huh", "what?", "done", "uh uh", "hold", "you", "u", "you're", "sure",
                    "ur", "you are"],
        "your": ["uh uh", "you are", "uh huh", "your", "next", "ur", "sure", "u", "you're", "you", "what?", "hold",
                 "like", "done"],
        "you're": ["you", "you're", "ur", "next", "uh uh", "you are", "u", "your", "what?", "uh huh", "sure", "done",
                   "like", "hold"]
    }

    if label not in step2:
        error("Label not in solver list.")
        return

    solution("\n👉 Press the FIRST matching button in this priority order:\n")
    print(" → ".join(step2[label]))

def memory_module():
    print("\n=== KTANE MEMORY SOLVER ===")

    pos = {}
    label = {}

    # ----- Stage 1 -----
    d = ask_int("Stage 1 display number: ", 1, 4)

    if d in [1,2]:
        p = 2
    elif d == 3:
        p = 3
    elif d == 4:
        p = 4

    solution(f"👉 Press position {p}")
    pos[1] = p
    label[1] = ask_int("Enter the LABEL of the button you pressed: ")

    # ----- Stage 2 -----
    d = ask_int("\nStage 2 display number: ")

    if d == 1:
        l = 4
        solution("👉 Press the button labeled 4")
    elif d == 2:
        p = pos[1]
        solution(f"👉 Press position {p}")
    elif d == 3:
        p = 1
        solution("👉 Press position 1")
    elif d == 4:
        p = pos[1]
        solution(f"👉 Press position {p}")

    pos[2] = ask_int("Enter POSITION pressed: ")
    label[2] = ask_int("Enter LABEL of that button: ")

    # ----- Stage 3 -----
    d = ask_int("\nStage 3 display number: ")

    if d == 1:
        l = label[2]
        solution(f"👉 Press the button labeled {l}")
    elif d == 2:
        l = label[1]
        solution(f"👉 Press the button labeled {l}")
    elif d == 3:
        solution("👉 Press position 3")
    elif d == 4:
        solution("👉 Press the button labeled 4")

    pos[3] = ask_int("Enter POSITION pressed: ")
    label[3] = ask_int("Enter LABEL of that button: ")

    # ----- Stage 4 -----
    d = ask_int("\nStage 4 display number: ")

    if d == 1:
        solution(f"👉 Press position {pos[1]}")
    elif d == 2:
        solution("👉 Press position 1")
    elif d == 3:
        solution(f"👉 Press position {pos[2]}")
    elif d == 4:
        solution(f"👉 Press position {pos[2]}")

    pos[4] = ask_int("Enter POSITION pressed: ")
    label[4] = ask_int("Enter LABEL of that button: ")

    # ----- Stage 5 -----
    d = ask_int("\nStage 5 display number: ")

    if d == 1:
        solution(f"👉 Press the button labeled {label[1]}")
    elif d == 2:
        solution(f"👉 Press the button labeled {label[2]}")
    elif d == 3:
        solution(f"👉 Press the button labeled {label[4]}")
    elif d == 4:
        solution(f"👉 Press the button labeled {label[3]}")

    solution("\n✅ Module should now be disarmed.")

def morse_module():
    global morse_reference_open

    print("\n=== KTANE MORSE CODE SOLVER ===")

    # open reference image
    if not morse_reference_open:

        print("Opening Morse reference image...\n")
        print("Note: Close the image manually when finished.\n")

        image_path = resource_path("assets/morse_reference.png")

        try:
            if platform.system() == "Windows":
                os.startfile(image_path)
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", image_path])
            else:
                subprocess.Popen(["xdg-open", image_path])

            morse_reference_open = True

        except Exception as e:
            error(f"Failed to open image: {e}")

    print("Enter Morse (. and -) OR letters you've decoded.\n")

    words = {
        "shell": "3.505 MHz",
        "halls": "3.515 MHz",
        "slick": "3.522 MHz",
        "trick": "3.532 MHz",
        "boxes": "3.535 MHz",
        "leaks": "3.542 MHz",
        "strobe": "3.545 MHz",
        "bistro": "3.552 MHz",
        "flick": "3.555 MHz",
        "bombs": "3.565 MHz",
        "break": "3.572 MHz",
        "brick": "3.575 MHz",
        "steak": "3.582 MHz",
        "sting": "3.592 MHz",
        "vector": "3.595 MHz",
        "beats": "3.600 MHz"
    }

    entry = get_input(
        "Enter Morse (space between letters) or letters: "
    )

    # detect input style
    if "." in entry or "-" in entry:

        guess = decode_morse(entry)

        print(f"Decoded letters: {guess.upper()}")

    else:

        guess = entry.lower()

    matches = [w for w in words if w.startswith(guess)]

    if len(matches) == 1:

        word = matches[0]

        solution(f"\n👉 WORD: {word.upper()}")
        solution(f"👉 SET FREQUENCY TO {words[word]}")

    elif len(matches) > 1:

        warning("\nPossible matches:")

        for m in matches:
            print(m)

    else:

        error("No matching word found.")

def complicated_wires(bomb):
    print("\n=== KTANE COMPLICATED WIRES SOLVER ===")

    red = ask("Does the wire have RED coloring")
    blue = ask("Does the wire have BLUE coloring")
    star = ask("Is there a STAR symbol")
    led = ask("Is the LED ON")

    # determine instruction letter
    if not red and not blue and not star and not led:
        rule = "C"
    elif red and blue and star and led:
        rule = "D"
    elif red and not blue and not star and not led:
        rule = "S"
    elif not red and blue and not star and not led:
        rule = "S"
    elif red and blue and not star and not led:
        rule = "S"
    elif red and not blue and star and not led:
        rule = "C"
    elif not red and blue and star and not led:
        rule = "D"
    elif not red and not blue and star and not led:
        rule = "C"
    elif red and not blue and not star and led:
        rule = "B"
    elif not red and blue and not star and led:
        rule = "S"
    elif red and blue and not star and led:
        rule = "S"
    elif red and not blue and star and led:
        rule = "B"
    elif not red and blue and star and led:
        rule = "P"
    elif not red and not blue and star and led:
        rule = "D"
    else:
        rule = "D"

    print(f"\nRule: {rule}")

    if rule == "C":
        solution("👉 CUT the wire")

    elif rule == "D":
        solution("👉 DO NOT cut the wire")

    elif rule == "S":
        if bomb["serial_even"]:
            solution("👉 CUT the wire")
        else:
            solution("👉 DO NOT cut")

    elif rule == "P":
        if bomb["parallel"]:
            solution("👉 CUT the wire")
        else:
            solution("👉 DO NOT cut")

    elif rule == "B":
        if bomb["batteries"] >= 2:
            solution("👉 CUT the wire")
        else:
            solution("👉 DO NOT cut")

def wire_sequences():
    print("\n=== KTANE WIRE SEQUENCES SOLVER ===")

    red_rules = [
        ["C"],
        ["B"],
        ["A"],
        ["A","C"],
        ["B"],
        ["A","C"],
        ["A","B","C"],
        ["A","B"],
        ["B"]
    ]

    blue_rules = [
        ["B"],
        ["A","C"],
        ["B"],
        ["A"],
        ["B"],
        ["B","C"],
        ["C"],
        ["A","C"],
        ["A"]
    ]

    black_rules = [
        ["A","B","C"],
        ["A","C"],
        ["B"],
        ["A","C"],
        ["B"],
        ["B","C"],
        ["A","B"],
        ["C"],
        ["C"]
    ]

    counts = {"red":0, "blue":0, "black":0}

    while True:
        color = ask_choice(
            "Wire color (red/blue/black/next/exit): ",
            ["red", "blue", "black", "next", "exit"]
        )

        if color == "exit":
            break
        if color == "next":
            warning("➡ Moving to next panel")
            continue

        dest = ask_choice("Connected to (A/B/C): ", ["a","b","c"]).upper()

        counts[color] += 1
        occ = counts[color] - 1

        if color == "red":
            allowed = red_rules[occ]
        elif color == "blue":
            allowed = blue_rules[occ]
        elif color == "black":
            allowed = black_rules[occ]
        else:
            error("Invalid color.")
            continue

        if dest in allowed:
            solution("👉 CUT the wire")
        else:
            solution("👉 DO NOT cut")

def passwords_module():
    print("\n=== KTANE PASSWORD SOLVER ===")

    words = [
        "about","after","again","below","could",
        "every","first","found","great","house",
        "large","learn","never","other","place",
        "plant","point","right","small","sound",
        "spell","still","study","their","there",
        "these","thing","think","three","water",
        "where","which","world","would","write"
    ]

    possible = words.copy()

    for col in range(5):
        letters = ask_letters(f"Letters in column {col+1}: ")

        possible = [w for w in possible if w[col] in letters]

        warning("\nPossible words:")
        for w in possible:
            print(w)

        if len(possible) == 1:
            warning(f"\n👉 PASSWORD: {possible[0].upper()}")
            return

        if len(possible) == 0:
            error("No possible words. Check inputs.")
            return

    if len(possible) > 1:
        warning("\nStill multiple possibilities. Check more letters.")

def show_bomb_info(bomb):
    print("\n=== BOMB INFO ===")

    for key, value in bomb.items():
        print(f"{key}: {value}")

def keypad_module():
    global keypad_reference_open

    if keypad_reference_open:
        print("\nKeypad reference already open.")
        print("If you need to close it, please close the image window manually.\n")
        return

    print("\nOpening keypad reference image...\n")
    print("Note: Close the image manually when finished.\n")

    image_path = resource_path("assets/keypad_reference.png")

    try:
        if platform.system() == "Windows":
            os.startfile(image_path)
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", image_path])
        else:
            subprocess.Popen(["xdg-open", image_path])

        keypad_reference_open = True

    except Exception as e:
        error("Failed to open image:", e)

def maze_reference_module():
    print("\n=== KTANE MAZE SOLVER ===")
    print("=== Credit to @mingmingrr ===")
    import maze
    maze

def run_module(module_func):

    while True:

        try:
            module_func()

        except QuitModule:
            print("\nReturning to main menu.")
            break

        choice = input(
            "\nPress Enter to run again or type 'q' to return\n> "
        ).strip().lower()

        if choice == "q":
            break

def main():

    # hide terminal cursor
    print("\033[?25l", end="")
    start_screen()

    # Wait for start command
    while True:
        cmd = input("> ").lower().strip()

        if cmd == "start":
            break
        elif cmd == "exit":
            return
        else:
            print("Type 'start' to begin.")

    print("\n=== KTANE DEFUSAL TERMINAL ===")
    print("Type 'help' to see available commands.\n")
    print("\n\n\n\n")

    bomb = bomb_setup()
    print("\033[2J\033[H", end="")
    draw_header()

    commands = {
        "wires": lambda: run_module(lambda: wires_module(bomb)),
        "button": lambda: run_module(lambda: button_module(bomb)),
        "simon": lambda: run_module(lambda: simon_says_module(bomb)),
        "who": lambda: run_module(whos_on_first),
        "memory": lambda: run_module(memory_module),
        "keypad": lambda: run_module(keypad_module),
        "maze": lambda: run_module(maze_reference_module),
        "morse": lambda: run_module(morse_module),
        "complicated": lambda: run_module(lambda: complicated_wires(bomb)),
        "sequences": lambda: run_module(wire_sequences),
        "passwords": lambda: run_module(passwords_module),

        "timer start": start_timer,
        "timer stop": stop_timer,
        "strike": add_strike,
        "status": status
    }

    while True:
        cmd = input("\n> ").lower().strip()

        if not cmd:
            continue

        if cmd == "exit":
            print("\033[?25h", end="")
            print("Exiting defusal terminal.")
            break

        elif cmd.startswith("timer start"):

            parts = cmd.split()

            if len(parts) == 3:
                start_timer(int(parts[2]))
            else:
                start_timer()

        elif cmd == "help":
            print("""
Available commands:

wires
button
simon
who
keypad
maze
memory
morse
complicated
sequences
passwords

timer start
timer stop
strike 

status  - displays timer and strike status
info    - show stored bomb information
reset   - setup a new bomb
exit    - quit program

q + enter key - to quit any module at any time.
""")

        elif cmd == "info":
            show_bomb_info(bomb)




        elif cmd == "reset":

            global strikes, bomb_end_time, timer_running, keypad_reference_open, morse_reference_open

            # stop timer thread
            timer_running = False

            strikes = 0
            bomb_end_time = None

            # reset reference flags
            keypad_reference_open = False
            morse_reference_open = False

            # clear screen before setup
            print("\033[2J\033[H", end="")

            bomb = bomb_setup()

            # clear setup text before returning to console
            print("\033[2J\033[H", end="")

            draw_header()

        elif cmd in commands:
            commands[cmd]()

        else:
            print("Unknown command. Type 'help' for available commands.")

if __name__ == "__main__":
    main()



