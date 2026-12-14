import tkinter as tk

# ===============================
# Keypad column definitions
# ===============================

keypad_columns = [

["Ϙ","Ѧ","ƛ","ϟ","Ѭ","ϗ","Ͽ"],

["Ӭ","Ϙ","Ͽ","Ҩ","☆","ϗ","¿"],

["©","Ѽ","Ҩ","҂","ƛ","☆","¿"],

["б","¶","Ѣ","҂","Ӭ","¿","ټ"],

["Ψ","ټ","Ѣ","Ͼ","¶","Ѯ","★"],

["б","Ӭ","#","æ","Ψ","Ѯ","Ω"]

]

# ===============================
# All selectable symbols
# ===============================

symbols = [
"©","★","☆","Ѭ","ϟ","Ω","Ѯ","ټ","Ͽ",
"б","ϗ","Ѧ","æ","҂","Ӭ","Й","¿","ƛ",
"¶","C","⊂","Ψ","Ϙ","#","Ѽ","λ","Ҩ"
]

selected = []

# ===============================
# Solver
# ===============================

def solve_keypad(symbols_selected):

    for column in keypad_columns:

        if all(sym in column for sym in symbols_selected):

            return [sym for sym in column if sym in symbols_selected]

    return None

# ===============================
# Button click handler
# ===============================

def select_symbol(sym):

    if sym in selected:
        return

    if len(selected) < 4:
        selected.append(sym)

    if len(selected) == 4:

        order = solve_keypad(selected)

        if order:
            result_label.config(
                text="Press in order: " + " → ".join(order)
            )
        else:
            result_label.config(text="No matching column found")

# ===============================
# Reset
# ===============================

def reset():

    selected.clear()
    result_label.config(text="Select 4 symbols")

# ===============================
# GUI
# ===============================

root = tk.Tk()
root.title("KTANE Keypad Solver")

title = tk.Label(
    root,
    text="Choose the 4 symbols shown on the keypad",
    font=("Arial", 14)
)
title.pack(pady=10)

frame = tk.Frame(root)
frame.pack()

for i, sym in enumerate(symbols):

    btn = tk.Button(
        frame,
        text=sym,
        width=4,
        height=2,
        font=("Arial", 14),
        command=lambda s=sym: select_symbol(s)
    )

    btn.grid(row=i//9, column=i%9, padx=5, pady=5)

result_label = tk.Label(
    root,
    text="Select 4 symbols",
    font=("Arial", 14),
    fg="green"
)

result_label.pack(pady=10)

reset_btn = tk.Button(
    root,
    text="Reset",
    command=reset,
    width=10
)

reset_btn.pack(pady=5)

root.mainloop()