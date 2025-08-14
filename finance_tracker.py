import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt


# --- DATABASE SETUP ---
conn = sqlite3.connect("finance_data.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        type TEXT,
        category TEXT,
        amount REAL,
        note TEXT
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS savings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        goal_name TEXT,
        target_amount REAL,
        saved_amount REAL
    )
""")

conn.commit()


# --- MAIN APP CLASS ---
class FinanceTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 Personal Finance Tracker")
        self.root.geometry("800x500")

        self.create_tabs()

    def create_tabs(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        self.tab_add = ttk.Frame(notebook)
        self.tab_history = ttk.Frame(notebook)
        self.tab_savings = ttk.Frame(notebook)
        self.tab_chart = ttk.Frame(notebook)

        notebook.add(self.tab_add, text="➕ Add Transaction")
        notebook.add(self.tab_history, text="📜 Transaction History")
        notebook.add(self.tab_savings, text="🎯 Savings Goals")
        notebook.add(self.tab_chart, text="📊 Spending Chart")

        self.build_add_tab()
        self.build_history_tab()
        self.build_savings_tab()
        self.build_chart_tab()

    # --- Add Transaction Tab ---
    def build_add_tab(self):
        ttk.Label(self.tab_add, text="Type:").grid(row=0, column=0, padx=10, pady=10)
        self.type_var = tk.StringVar()
        ttk.Combobox(self.tab_add, textvariable=self.type_var, values=["Income", "Expense"], state="readonly").grid(row=0, column=1)

        ttk.Label(self.tab_add, text="Category:").grid(row=1, column=0, padx=10, pady=10)
        self.cat_var = tk.StringVar()
        ttk.Combobox(self.tab_add, textvariable=self.cat_var, values=["Salary", "Food", "Bills", "Rent", "Entertainment", "Misc"], state="readonly").grid(row=1, column=1)

        ttk.Label(self.tab_add, text="Amount:").grid(row=2, column=0, padx=10, pady=10)
        self.amount_entry = ttk.Entry(self.tab_add)
        self.amount_entry.grid(row=2, column=1)

        ttk.Label(self.tab_add, text="Note:").grid(row=3, column=0, padx=10, pady=10)
        self.note_entry = ttk.Entry(self.tab_add)
        self.note_entry.grid(row=3, column=1)

        ttk.Button(self.tab_add, text="Add Transaction", command=self.add_transaction).grid(row=4, columnspan=2, pady=20)

    def add_transaction(self):
        t_type = self.type_var.get()
        category = self.cat_var.get()
        try:
            amount = float(self.amount_entry.get())
        except:
            messagebox.showerror("Error", "Amount must be a number.")
            return

        note = self.note_entry.get()
        date = datetime.now().strftime("%Y-%m-%d")

        if not t_type or not category or not amount:
            messagebox.showwarning("Missing", "Please fill all fields.")
            return

        cursor.execute("INSERT INTO transactions (date, type, category, amount, note) VALUES (?, ?, ?, ?, ?)",
                       (date, t_type, category, amount, note))
        conn.commit()

        self.amount_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)

        messagebox.showinfo("Success", "Transaction Added!")

    # --- Transaction History Tab ---
    def build_history_tab(self):
        self.tree = ttk.Treeview(self.tab_history, columns=("Date", "Type", "Category", "Amount", "Note"), show="headings")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Amount", text="Amount")
        self.tree.heading("Note", text="Note")
        self.tree.pack(expand=True, fill="both")

        ttk.Button(self.tab_history, text="🔄 Refresh", command=self.load_history).pack(pady=10)

    def load_history(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        cursor.execute("SELECT date, type, category, amount, note FROM transactions ORDER BY date DESC")
        for row in cursor.fetchall():
            self.tree.insert("", tk.END, values=row)

    # --- Savings Goals Tab ---
    def build_savings_tab(self):
        ttk.Label(self.tab_savings, text="Goal Name:").grid(row=0, column=0, padx=10, pady=10)
        self.goal_entry = ttk.Entry(self.tab_savings)
        self.goal_entry.grid(row=0, column=1)

        ttk.Label(self.tab_savings, text="Target Amount:").grid(row=1, column=0, padx=10, pady=10)
        self.target_entry = ttk.Entry(self.tab_savings)
        self.target_entry.grid(row=1, column=1)

        ttk.Button(self.tab_savings, text="Add Goal", command=self.add_goal).grid(row=2, columnspan=2, pady=10)

        self.savings_text = tk.Text(self.tab_savings, width=60, height=10)
        self.savings_text.grid(row=3, columnspan=2, padx=10, pady=10)

        ttk.Button(self.tab_savings, text="🔄 Show Goals", command=self.load_goals).grid(row=4, columnspan=2, pady=5)

    def add_goal(self):
        name = self.goal_entry.get()
        try:
            target = float(self.target_entry.get())
        except:
            messagebox.showerror("Error", "Target must be a number.")
            return

        if not name or target <= 0:
            messagebox.showwarning("Invalid", "Please enter valid data.")
            return

        cursor.execute("INSERT INTO savings (goal_name, target_amount, saved_amount) VALUES (?, ?, 0)",
                       (name, target))
        conn.commit()

        self.goal_entry.delete(0, tk.END)
        self.target_entry.delete(0, tk.END)

        messagebox.showinfo("Success", "Goal added!")

    def load_goals(self):
        self.savings_text.delete("1.0", tk.END)
        cursor.execute("SELECT goal_name, target_amount, saved_amount FROM savings")
        rows = cursor.fetchall()
        for name, target, saved in rows:
            percent = (saved / target) * 100 if target else 0
            self.savings_text.insert(tk.END, f"{name}: ${saved:.2f} / ${target:.2f} ({percent:.1f}%)\n")

    # --- Chart Tab ---
    def build_chart_tab(self):
        ttk.Button(self.tab_chart, text="📊 Show Expense Chart", command=self.show_chart).pack(pady=50)

    def show_chart(self):
        cursor.execute("SELECT category, SUM(amount) FROM transactions WHERE type='Expense' GROUP BY category")
        data = cursor.fetchall()

        if not data:
            messagebox.showinfo("No Data", "No expense data to plot.")
            return

        categories = [x[0] for x in data]
        amounts = [x[1] for x in data]

        plt.figure(figsize=(6,6))
        plt.pie(amounts, labels=categories, autopct="%1.1f%%", startangle=140)
        plt.title("Expense Breakdown")
        plt.axis("equal")
        plt.show()


# --- RUN APP ---
if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceTrackerApp(root)
    root.mainloop()
