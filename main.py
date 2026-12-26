
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

# ---------------- DATABASE ----------------

conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    amount REAL NOT NULL
)
""")
conn.commit()


# ---------------- FUNCTIONS ----------------

def add_expense():
    expense_date = date_entry.get().strip()
    category = category_box.get().strip()
    description = description_entry.get().strip()
    amount = amount_entry.get().strip()

    if not expense_date or not category or not amount:
        messagebox.showwarning("Missing Data", "Please fill in date, category and amount.")
        return

    try:
        date.fromisoformat(expense_date)
        amount = float(amount)

        if amount <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Enter a valid date (YYYY-MM-DD) and positive amount."
        )
        return

    cursor.execute("""
        INSERT INTO expenses (expense_date, category, description, amount)
        VALUES (?, ?, ?, ?)
    """, (expense_date, category, description, amount))

    conn.commit()

    clear_fields()
    show_expenses()


def show_expenses(category=None):
    for item in expense_table.get_children():
        expense_table.delete(item)

    if category and category != "All":
        cursor.execute("""
            SELECT * FROM expenses
            WHERE category = ?
            ORDER BY expense_date DESC
        """, (category,))
    else:
        cursor.execute("""
            SELECT * FROM expenses
            ORDER BY expense_date DESC
        """)

    for row in cursor.fetchall():
        expense_table.insert("", tk.END, values=row)

    update_summary()


def delete_expense():
    selected = expense_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Please select an expense.")
        return

    expense_id = expense_table.item(selected[0])["values"][0]

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this expense?"
    )

    if confirm:
        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        show_expenses()


def search_expenses():
    show_expenses(search_box.get())


def update_summary():
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses")
    total = cursor.fetchone()[0]

    current_month = date.today().strftime("%Y-%m")

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE substr(expense_date, 1, 7) = ?
    """, (current_month,))

    monthly = cursor.fetchone()[0]

    total_label.config(text=f"Total Expenses: ₹{total:.2f}")
    monthly_label.config(text=f"This Month: ₹{monthly:.2f}")


def clear_fields():
    date_entry.delete(0, tk.END)
    date_entry.insert(0, date.today().isoformat())

    category_box.set("")
    description_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)


def close_app():
    conn.close()
    root.destroy()


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("950x650")
root.configure(bg="#eef2f7")

# Heading
heading = tk.Label(
    root,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg="#263859",
    fg="white",
    pady=15
)
heading.pack(fill=tk.X)

# Input Frame
input_frame = tk.LabelFrame(
    root,
    text="Add New Expense",
    font=("Arial", 12, "bold"),
    padx=15,
    pady=15,
    bg="#eef2f7"
)
input_frame.pack(fill=tk.X, padx=20, pady=15)

# Date
tk.Label(input_frame, text="Date (YYYY-MM-DD):",
         bg="#eef2f7").grid(row=0, column=0, padx=8, pady=8)

date_entry = tk.Entry(input_frame, width=20)
date_entry.grid(row=0, column=1, padx=8)
date_entry.insert(0, date.today().isoformat())

# Category
tk.Label(input_frame, text="Category:",
         bg="#eef2f7").grid(row=0, column=2, padx=8)

category_box = ttk.Combobox(
    input_frame,
    values=["Food", "Travel", "Shopping", "Education",
            "Bills", "Entertainment", "Other"],
    width=18
)
category_box.grid(row=0, column=3, padx=8)

# Description
tk.Label(input_frame, text="Description:",
         bg="#eef2f7").grid(row=1, column=0, padx=8, pady=8)

description_entry = tk.Entry(input_frame, width=20)
description_entry.grid(row=1, column=1, padx=8)

# Amount
tk.Label(input_frame, text="Amount (₹):",
         bg="#eef2f7").grid(row=1, column=2, padx=8)

amount_entry = tk.Entry(input_frame, width=20)
amount_entry.grid(row=1, column=3, padx=8)

# Add Button
tk.Button(
    input_frame,
    text="Add Expense",
    command=add_expense,
    bg="#263859",
    fg="white",
    width=18
).grid(row=2, column=1, pady=15)

tk.Button(
    input_frame,
    text="Clear",
    command=clear_fields,
    width=12
).grid(row=2, column=2, pady=15)


# ---------------- SUMMARY ----------------

summary_frame = tk.Frame(root, bg="#eef2f7")
summary_frame.pack(fill=tk.X, padx=20, pady=5)

total_label = tk.Label(
    summary_frame,
    text="Total Expenses: ₹0.00",
    font=("Arial", 14, "bold"),
    fg="#263859",
    bg="#eef2f7"
)
total_label.pack(side=tk.LEFT, padx=15)

monthly_label = tk.Label(
    summary_frame,
    text="This Month: ₹0.00",
    font=("Arial", 14, "bold"),
    fg="#16803c",
    bg="#eef2f7"
)
monthly_label.pack(side=tk.RIGHT, padx=15)


# ---------------- SEARCH ----------------

search_frame = tk.Frame(root, bg="#eef2f7")
search_frame.pack(fill=tk.X, padx=20, pady=10)

tk.Label(
    search_frame,
    text="Search Category:",
    bg="#eef2f7"
).pack(side=tk.LEFT, padx=5)

search_box = ttk.Combobox(
    search_frame,
    values=["All", "Food", "Travel", "Shopping",
            "Education", "Bills", "Entertainment", "Other"],
    width=20
)
search_box.pack(side=tk.LEFT, padx=5)
search_box.set("All")

tk.Button(
    search_frame,
    text="Search",
    command=search_expenses
).pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="Show All",
    command=lambda: show_expenses()
).pack(side=tk.LEFT, padx=5)


# ---------------- EXPENSE TABLE ----------------

table_frame = tk.Frame(root)
table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

columns = ("ID", "Date", "Category", "Description", "Amount")

expense_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:
    expense_table.heading(col, text=col)

expense_table.column("ID", width=50, anchor=tk.CENTER)
expense_table.column("Date", width=130, anchor=tk.CENTER)
expense_table.column("Category", width=130, anchor=tk.CENTER)
expense_table.column("Description", width=300)
expense_table.column("Amount", width=120, anchor=tk.CENTER)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient=tk.VERTICAL,
    command=expense_table.yview
)

expense_table.configure(yscrollcommand=scrollbar.set)

expense_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


# ---------------- DELETE BUTTON ----------------

tk.Button(
    root,
    text="Delete Selected Expense",
    command=delete_expense,
    bg="#c0392b",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=15,
    pady=8
).pack(pady=10)


# ---------------- START APPLICATION ----------------

show_expenses()

root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
