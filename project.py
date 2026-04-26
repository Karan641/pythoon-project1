import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime

# ---------------- DATABASE SETUP ----------------
conn = sqlite3.connect("todo.db")
cursor = conn.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
)
""")

# Create tasks table
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    task TEXT,
    category TEXT,
    date TEXT,
    status INTEGER
)
""")

conn.commit()

current_user = None   # stores logged-in user

# ---------------- AUTH FUNCTIONS ----------------
def register():
    username = user_entry.get()
    password = pass_entry.get()

    if username == "" or password == "":
        messagebox.showwarning("Warning", "Enter username and password")
        return

    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    if cursor.fetchone():
        messagebox.showerror("Error", "User already exists")
    else:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        messagebox.showinfo("Success", "Registered successfully")

def login():
    global current_user
    username = user_entry.get()
    password = pass_entry.get()

    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    if cursor.fetchone():
        current_user = username
        messagebox.showinfo("Success", "Login successful")
        open_main_app()
    else:
        messagebox.showerror("Error", "Invalid credentials")

# ---------------- MAIN APP ----------------
def open_main_app():
    login_window.destroy()

    global root, task_entry, category_entry, date_entry, listbox

    root = tk.Tk()
    root.title("To-Do App")
    root.geometry("450x520")
    root.configure(bg="skyblue")

    # Title
    tk.Label(root, text=f"Welcome {current_user}",
             bg="skyblue", font=("Arial", 14, "bold")).pack(pady=10)

    # -------- INPUT FIELDS (WITH LABELS OUTSIDE) --------
    tk.Label(root, text="Task", bg="skyblue").pack()
    task_entry = tk.Entry(root, width=30)
    task_entry.pack(pady=5)

    tk.Label(root, text="Category", bg="skyblue").pack()
    category_entry = tk.Entry(root, width=30)
    category_entry.pack(pady=5)

    tk.Label(root, text="Date (YYYY-MM-DD)", bg="skyblue").pack()
    date_entry = tk.Entry(root, width=30)
    date_entry.pack(pady=5)

    # -------- BUTTONS --------
    tk.Button(root, text="Add Task", bg="white", command=add_task).pack(pady=5)
    tk.Button(root, text="Complete Task", bg="white", command=complete_task).pack(pady=5)
    tk.Button(root, text="Delete Task", bg="white", command=delete_task).pack(pady=5)

    # -------- TASK DISPLAY --------
    listbox = tk.Listbox(root, width=50, height=15)
    listbox.pack(pady=10)

    load_tasks()

    root.mainloop()

# ---------------- TASK FUNCTIONS ----------------
def add_task():
    task = task_entry.get()
    category = category_entry.get()
    date = date_entry.get()

    # Validation
    if task == "" or category == "" or date == "":
        messagebox.showwarning("Warning", "Fill all fields")
        return

    # Date format check
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except:
        messagebox.showerror("Error", "Invalid date format (YYYY-MM-DD)")
        return

    # Insert into database
    cursor.execute("""
    INSERT INTO tasks (user, task, category, date, status)
    VALUES (?, ?, ?, ?, 0)
    """, (current_user, task, category, date))
    conn.commit()

    load_tasks()

def load_tasks():
    listbox.delete(0, tk.END)

    cursor.execute("SELECT * FROM tasks WHERE user=?", (current_user,))
    for row in cursor.fetchall():
        status = "✔" if row[5] == 1 else "✘"
        listbox.insert(tk.END, f"{row[2]} | {row[3]} | {row[4]} [{status}]")

def complete_task():
    try:
        index = listbox.curselection()[0]

        cursor.execute("SELECT id FROM tasks WHERE user=?", (current_user,))
        task_id = cursor.fetchall()[index][0]

        cursor.execute("UPDATE tasks SET status=1 WHERE id=?", (task_id,))
        conn.commit()

        load_tasks()
    except:
        messagebox.showwarning("Warning", "Select a task")

def delete_task():
    try:
        index = listbox.curselection()[0]

        cursor.execute("SELECT id FROM tasks WHERE user=?", (current_user,))
        task_id = cursor.fetchall()[index][0]

        cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()

        load_tasks()
    except:
        messagebox.showwarning("Warning", "Select a task")

# ---------------- LOGIN WINDOW ----------------
login_window = tk.Tk()
login_window.title("Login / Register")
login_window.geometry("300x250")
login_window.configure(bg="skyblue")

tk.Label(login_window, text="Username", bg="skyblue").pack()
user_entry = tk.Entry(login_window)
user_entry.pack()

tk.Label(login_window, text="Password", bg="skyblue").pack()
pass_entry = tk.Entry(login_window, show="*")
pass_entry.pack()

tk.Button(login_window, text="Login", bg="white", command=login).pack(pady=5)
tk.Button(login_window, text="Register", bg="white", command=register).pack(pady=5)

login_window.mainloop()