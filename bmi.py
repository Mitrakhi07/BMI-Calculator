import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS bmi_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    weight REAL,
    height REAL,
    bmi REAL,
    category TEXT,
    date TEXT
)
""")

conn.commit()

def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return round(weight / (height_m ** 2), 2)

def get_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def save_record(name, weight, height, bmi, category, date):
    cursor.execute("""
    INSERT INTO bmi_records (name, weight, height, bmi, category, date)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (name, weight, height, bmi, category, date))
    conn.commit()

def fetch_records(name):
    cursor.execute("""
    SELECT date, bmi FROM bmi_records
    WHERE name=?
    ORDER BY id
    """, (name,))
    return cursor.fetchall()

def calculate():
    try:
        name = name_entry.get().strip()
        weight = float(weight_entry.get())
        height = float(height_entry.get())

        if not name or weight <= 0 or height <= 0:
            raise ValueError

        bmi = calculate_bmi(weight, height)
        category = get_category(bmi)

        result_label.config(
            text=f"BMI: {bmi} ({category})",
            fg="green"
        )

        date = datetime.now().strftime("%Y-%m-%d")

        save_record(
            name,
            weight,
            height,
            bmi,
            category,
            date
        )

        load_history(name)

    except:
        messagebox.showerror(
            "Error",
            "Enter valid input values"
        )
        raise

def load_history(name):
    for row in tree.get_children():
        tree.delete(row)

    records = fetch_records(name)

    for record in records:
        tree.insert("", tk.END, values=record)

def show_graph():
    name = name_entry.get().strip()

    records = fetch_records(name)

    if not records:
        messagebox.showinfo(
            "No Data",
            "No records found"
        )
        return

    dates = [r[0] for r in records]
    bmi_values = [r[1] for r in records]

    plt.figure(figsize=(7, 4))
    plt.plot(dates, bmi_values, marker="o", color="blue")
    plt.title(f"{name}'s BMI Trend")
    plt.xlabel("Date")
    plt.ylabel("BMI")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

root = tk.Tk()
root.title("Advanced BMI Calculator")
root.geometry("650x550")
root.config(bg="#f0f4f7")

title = tk.Label(
    root,
    text="BMI Calculator",
    font=("Arial", 22, "bold"),
    bg="#f0f4f7",
    fg="#1f4e79"
)
title.pack(pady=15)

frame = tk.Frame(root, bg="#f0f4f7")
frame.pack(pady=10)

tk.Label(
    frame,
    text="Name",
    font=("Arial", 12),
    bg="#f0f4f7"
).grid(row=0, column=0, padx=10, pady=10)

name_entry = tk.Entry(frame, font=("Arial", 12), width=25)
name_entry.grid(row=0, column=1)

tk.Label(
    frame,
    text="Weight (kg)",
    font=("Arial", 12),
    bg="#f0f4f7"
).grid(row=1, column=0, padx=10, pady=10)

weight_entry = tk.Entry(frame, font=("Arial", 12), width=25)
weight_entry.grid(row=1, column=1)

tk.Label(
    frame,
    text="Height (cm)",
    font=("Arial", 12),
    bg="#f0f4f7"
).grid(row=2, column=0, padx=10, pady=10)

height_entry = tk.Entry(frame, font=("Arial", 12), width=25)
height_entry.grid(row=2, column=1)

btn_frame = tk.Frame(root, bg="#f0f4f7")
btn_frame.pack(pady=15)

tk.Button(
    btn_frame,
    text="Calculate BMI",
    font=("Arial", 12, "bold"),
    bg="#4caf50",
    fg="white",
    width=15,
    command=calculate
).grid(row=0, column=0, padx=10)

tk.Button(
    btn_frame,
    text="Show Graph",
    font=("Arial", 12, "bold"),
    bg="#2196f3",
    fg="white",
    width=15,
    command=show_graph
).grid(row=0, column=1, padx=10)

result_label = tk.Label(
    root,
    text="Your BMI Result",
    font=("Arial", 16, "bold"),
    bg="#f0f4f7"
)

result_label.pack(pady=15)

tree = ttk.Treeview(
    root,
    columns=("Date", "BMI"),
    show="headings",
    height=10
)

tree.heading("Date", text="Date")
tree.heading("BMI", text="BMI")

tree.column("Date", width=200)
tree.column("BMI", width=150)

tree.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)

root.mainloop()