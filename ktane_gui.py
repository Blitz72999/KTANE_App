import tkinter as tk
import time
import ktane_test as ktane

bomb = None
timer_end = None
strikes = 0

# -------------------------
# Timer system
# -------------------------

def update_timer():
    global timer_end

    if timer_end:
        remaining = int(timer_end - time.time())

        if remaining <= 0:
            timer_label.config(text="TIME: 0:00")
        else:
            minutes = remaining // 60
            seconds = remaining % 60
            timer_label.config(text=f"TIME: {minutes}:{seconds:02d}")

    root.after(1000, update_timer)


# -------------------------
# Bomb Setup
# -------------------------

def setup_bomb():

    global bomb, timer_end, strikes

    serial = serial_entry.get().upper()
    batteries = int(battery_entry.get())
    parallel = parallel_var.get()
    frk = frk_var.get()
    car = car_var.get()
    minutes = float(timer_entry.get())

    last_digit = next((int(c) for c in reversed(serial) if c.isdigit()),0)

    bomb = {
        "serial": serial,
        "serial_odd": last_digit % 2 == 1,
        "serial_even": last_digit % 2 == 0,
        "serial_vowel": any(v in serial.lower() for v in "aeiou"),
        "batteries": batteries,
        "parallel": parallel,
        "frk": frk,
        "car": car
    }

    timer_end = time.time() + minutes * 60
    strikes = 0

    output("Bomb configured successfully")


# -------------------------
# Output display
# -------------------------

def output(text):

    console.insert(tk.END,text + "\n")
    console.see(tk.END)


# -------------------------
# Module Launchers
# -------------------------

def run_wires():
    ktane.wires_module(bomb)

def run_button():
    ktane.button_module(bomb)

def run_simon():
    ktane.simon_says_module(bomb)

def run_memory():
    ktane.memory_module()

def run_who():
    ktane.whos_on_first()

def run_morse():
    ktane.morse_module()

def run_keypad():
    ktane.keypad_module()

def run_sequences():
    ktane.wire_sequences()

def run_passwords():
    ktane.passwords_module()

# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("KTANE Defusal Console")
root.geometry("700x650")

title = tk.Label(root,text="KTANE DEFUSAL CONSOLE",
font=("Arial",20,"bold"))
title.pack(pady=10)

timer_label = tk.Label(root,text="TIME: --:--",font=("Arial",16))
timer_label.pack()

strike_label = tk.Label(root,text="STRIKES: 0 / 3",font=("Arial",12))
strike_label.pack()

# -------------------------
# Bomb setup panel
# -------------------------

setup = tk.LabelFrame(root,text="Bomb Setup",padx=10,pady=10)
setup.pack(pady=10)

tk.Label(setup,text="Serial").grid(row=0,column=0)
serial_entry = tk.Entry(setup)
serial_entry.grid(row=0,column=1)

tk.Label(setup,text="Batteries").grid(row=1,column=0)
battery_entry = tk.Entry(setup)
battery_entry.grid(row=1,column=1)

tk.Label(setup,text="Timer Minutes").grid(row=2,column=0)
timer_entry = tk.Entry(setup)
timer_entry.grid(row=2,column=1)

parallel_var = tk.BooleanVar()
frk_var = tk.BooleanVar()
car_var = tk.BooleanVar()

tk.Checkbutton(setup,text="Parallel Port",variable=parallel_var).grid(row=3,column=0)
tk.Checkbutton(setup,text="FRK Indicator",variable=frk_var).grid(row=3,column=1)
tk.Checkbutton(setup,text="CAR Indicator",variable=car_var).grid(row=3,column=2)

tk.Button(setup,text="Configure Bomb",command=setup_bomb).grid(row=4,column=0,columnspan=3,pady=5)

# -------------------------
# Module panel
# -------------------------

modules = tk.LabelFrame(root,text="Modules",padx=10,pady=10)
modules.pack(pady=10)

buttons = [
("Wires",run_wires),
("Button",run_button),
("Simon Says",run_simon),
("Who's On First",run_who),
("Memory",run_memory),
("Morse",run_morse),
("Keypad",run_keypad),
("Sequences",run_sequences),
("Passwords",run_passwords)
]

row = 0
col = 0

for text,cmd in buttons:

    b = tk.Button(modules,text=text,width=18,height=2,command=cmd)
    b.grid(row=row,column=col,padx=8,pady=8)

    col += 1
    if col > 2:
        col = 0
        row += 1

# -------------------------
# Output console
# -------------------------

console_frame = tk.LabelFrame(root,text="Console Output")
console_frame.pack(fill="both",expand=True,padx=10,pady=10)

console = tk.Text(console_frame,height=10)
console.pack(fill="both",expand=True)

# start timer loop
update_timer()

root.mainloop()