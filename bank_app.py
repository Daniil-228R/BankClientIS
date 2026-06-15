import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ============================================================
# БАЗА ДАННЫХ
# ============================================================

def connect_db():
    return sqlite3.connect('bank.db')

def create_tables():
    conn = connect_db()
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            last_name TEXT,
            first_name TEXT,
            middle_name TEXT,
            passport TEXT UNIQUE,
            phone TEXT
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS deposits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            amount REAL,
            rate REAL,
            start_date TEXT,
            term_months INTEGER
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS credits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            amount REAL,
            rate REAL,
            balance REAL,
            issue_date TEXT
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS operations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            type TEXT,
            amount REAL,
            date TEXT
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    ''')
    
    # Тестовые пользователи
    c.execute("INSERT OR IGNORE INTO users (login, password, role) VALUES ('admin', 'admin123', 'admin')")
    c.execute("INSERT OR IGNORE INTO users (login, password, role) VALUES ('manager', 'manager123', 'manager')")
    c.execute("INSERT OR IGNORE INTO users (login, password, role) VALUES ('user', 'user123', 'user')")
    
    conn.commit()
    conn.close()

def check_user(login, password):
    conn = connect_db()
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE login = ? AND password = ?", (login, password))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def add_client(last, first, middle, passport, phone):
    conn = connect_db()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO clients (last_name, first_name, middle_name, passport, phone) VALUES (?,?,?,?,?)",
                  (last, first, middle, passport, phone))
        conn.commit()
        conn.close()
        return True
    except:
        conn.close()
        return False

def get_all_clients():
    conn = connect_db()
    c = conn.cursor()
    c.execute("SELECT id, last_name, first_name, middle_name, passport, phone FROM clients")
    result = c.fetchall()
    conn.close()
    return result

def search_client(passport):
    conn = connect_db()
    c = conn.cursor()
    c.execute("SELECT * FROM clients WHERE passport = ?", (passport,))
    result = c.fetchone()
    conn.close()
    return result

def delete_client(client_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()

def open_deposit(client_id, amount, rate, term):
    conn = connect_db()
    c = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO deposits (client_id, amount, rate, start_date, term_months) VALUES (?,?,?,?,?)",
              (client_id, amount, rate, date, term))
    c.execute("INSERT INTO operations (client_id, type, amount, date) VALUES (?, 'Открытие вклада', ?, ?)",
              (client_id, amount, date))
    conn.commit()
    conn.close()

def apply_credit(client_id, amount, rate):
    conn = connect_db()
    c = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO credits (client_id, amount, rate, balance, issue_date) VALUES (?,?,?,?,?)",
              (client_id, amount, rate, amount, date))
    c.execute("INSERT INTO operations (client_id, type, amount, date) VALUES (?, 'Оформление кредита', ?, ?)",
              (client_id, amount, date))
    conn.commit()
    conn.close()

def get_client_operations(client_id):
    conn = connect_db()
    c = conn.cursor()
    c.execute("SELECT type, amount, date FROM operations WHERE client_id = ? ORDER BY date DESC", (client_id,))
    result = c.fetchall()
    conn.close()
    return result

# ============================================================
# ГЛАВНОЕ ОКНО ПРОГРАММЫ
# ============================================================

class BankApp:
    def __init__(self, username, role):
        self.username = username
        self.role = role
        self.window = tk.Tk()
        self.window.title(f"BankClientIS - {username} ({role})")
        self.window.geometry("950x650")
        
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill="both", expand=True)
        
        # Создаём вкладки
        self.create_clients_tab()
        self.create_deposits_tab()
        self.create_credits_tab()
        self.create_reports_tab()
        
        self.window.mainloop()
    
    # ==================== ВКЛАДКА КЛИЕНТЫ ====================
    def create_clients_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Клиенты")
        
        # Таблица
        columns = ("ID", "Фамилия", "Имя", "Отчество", "Паспорт", "Телефон")
        self.tree = ttk.Treeview(tab, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)
        self.tree.pack(fill="both", expand=True, pady=5)
        
        # Кнопки управления
        btn_frame = tk.Frame(tab)
        btn_frame.pack(fill="x", pady=5)
        tk.Button(btn_frame, text="Обновить список", command=self.refresh_clients).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Удалить выбранного", command=self.delete_selected, bg="red", fg="white").pack(side="left", padx=5)
        
        # Форма добавления
        add_frame = tk.LabelFrame(tab, text="Добавить нового клиента", font=("Arial", 10, "bold"))
        add_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(add_frame, text="Фамилия:").grid(row=0, column=0, padx=5, pady=5)
        self.last_entry = tk.Entry(add_frame, width=15)
        self.last_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Имя:").grid(row=0, column=2, padx=5, pady=5)
        self.first_entry = tk.Entry(add_frame, width=15)
        self.first_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(add_frame, text="Отчество:").grid(row=0, column=4, padx=5, pady=5)
        self.middle_entry = tk.Entry(add_frame, width=15)
        self.middle_entry.grid(row=0, column=5, padx=5, pady=5)
        
        tk.Label(add_frame, text="Паспорт (10 цифр):").grid(row=1, column=0, padx=5, pady=5)
        self.passport_entry = tk.Entry(add_frame, width=15)
        self.passport_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Телефон:").grid(row=1, column=2, padx=5, pady=5)
        self.phone_entry = tk.Entry(add_frame, width=15)
        self.phone_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Button(add_frame, text="Добавить клиента", command=self.add_client, bg="green", fg="white").grid(row=1, column=4, columnspan=2, padx=10, pady=5)
        
        # Поиск
        search_frame = tk.LabelFrame(tab, text="Поиск клиента по паспорту", font=("Arial", 10, "bold"))
        search_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(search_frame, text="Введите паспорт:").pack(side="left", padx=10)
        self.search_entry = tk.Entry(search_frame, width=20)
        self.search_entry.pack(side="left", padx=10)
        tk.Button(search_frame, text="Найти", command=self.search_client).pack(side="left", padx=10)
        self.search_result = tk.Label(search_frame, text="", fg="blue")
        self.search_result.pack(side="left", padx=20)
        
        self.refresh_clients()
    
    def refresh_clients(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for client in get_all_clients():
            self.tree.insert("", "end", values=client)
    
    def add_client(self):
        if add_client(self.last_entry.get(), self.first_entry.get(), self.middle_entry.get(),
                      self.passport_entry.get(), self.phone_entry.get()):
            messagebox.showinfo("Успех", "Клиент добавлен")
            self.refresh_clients()
        else:
            messagebox.showerror("Ошибка", "Клиент не добавлен. Возможно, такой паспорт уже есть.")
    
    def delete_selected(self):
        selected = self.tree.selection()
        if selected:
            client_id = self.tree.item(selected[0])['values'][0]
            if messagebox.askyesno("Подтверждение", "Удалить клиента?"):
                delete_client(client_id)
                self.refresh_clients()
                messagebox.showinfo("Удалено", "Клиент удалён")
    
    def search_client(self):
        passport = self.search_entry.get()
        client = search_client(passport)
        if client:
            self.search_result.config(text=f"Найден: {client[2]} {client[1]} {client[3]}, паспорт: {client[4]}")
        else:
            self.search_result.config(text="Клиент не найден")
    
    # ==================== ВКЛАДКА ВКЛАДЫ ====================
    def create_deposits_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Вклады")
        
        frame = tk.Frame(tab)
        frame.pack(pady=50)
        
        tk.Label(frame, text="ID клиента:", font=("Arial", 12)).grid(row=0, column=0, pady=10, padx=10)
        self.dep_client = tk.Entry(frame, width=20)
        self.dep_client.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(frame, text="Сумма вклада (руб):", font=("Arial", 12)).grid(row=1, column=0, pady=10, padx=10)
        self.dep_amount = tk.Entry(frame, width=20)
        self.dep_amount.grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(frame, text="Годовая ставка (%):", font=("Arial", 12)).grid(row=2, column=0, pady=10, padx=10)
        self.dep_rate = tk.Entry(frame, width=20)
        self.dep_rate.grid(row=2, column=1, pady=10, padx=10)
        
        tk.Label(frame, text="Срок (месяцев):", font=("Arial", 12)).grid(row=3, column=0, pady=10, padx=10)
        self.dep_term = tk.Entry(frame, width=20)
        self.dep_term.grid(row=3, column=1, pady=10, padx=10)
        
        tk.Button(frame, text="Открыть вклад", command=self.do_open_deposit, bg="#0055A4", fg="white", font=("Arial", 12)).grid(row=4, column=0, columnspan=2, pady=20)
    
    def do_open_deposit(self):
        try:
            open_deposit(int(self.dep_client.get()), float(self.dep_amount.get()),
                        float(self.dep_rate.get()), int(self.dep_term.get()))
            messagebox.showinfo("Успех", "Вклад успешно открыт")
        except:
            messagebox.showerror("Ошибка", "Проверьте правильность введённых данных")
    
    # ==================== ВКЛАДКА КРЕДИТЫ ====================
    def create_credits_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Кредиты")
        
        frame = tk.Frame(tab)
        frame.pack(pady=50)
        
        tk.Label(frame, text="ID клиента:", font=("Arial", 12)).grid(row=0, column=0, pady=10, padx=10)
        self.cred_client = tk.Entry(frame, width=20)
        self.cred_client.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(frame, text="Сумма кредита (руб):", font=("Arial", 12)).grid(row=1, column=0, pady=10, padx=10)
        self.cred_amount = tk.Entry(frame, width=20)
        self.cred_amount.grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(frame, text="Годовая ставка (%):", font=("Arial", 12)).grid(row=2, column=0, pady=10, padx=10)
        self.cred_rate = tk.Entry(frame, width=20)
        self.cred_rate.grid(row=2, column=1, pady=10, padx=10)
        
        tk.Button(frame, text="Оформить кредит", command=self.do_apply_credit, bg="#AA4400", fg="white", font=("Arial", 12)).grid(row=3, column=0, columnspan=2, pady=20)
    
    def do_apply_credit(self):
        try:
            apply_credit(int(self.cred_client.get()), float(self.cred_amount.get()), float(self.cred_rate.get()))
            messagebox.showinfo("Успех", "Кредит оформлен")
        except:
            messagebox.showerror("Ошибка", "Проверьте правильность введённых данных")
    
    # ==================== ВКЛАДКА ОТЧЁТЫ ====================
    def create_reports_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Отчёты")
        
        top_frame = tk.Frame(tab)
        top_frame.pack(fill="x", pady=10)
        
        tk.Label(top_frame, text="ID клиента:", font=("Arial", 12)).pack(side="left", padx=10)
        self.rep_client = tk.Entry(top_frame, width=20)
        self.rep_client.pack(side="left", padx=10)
        tk.Button(top_frame, text="Показать операции", command=self.show_report).pack(side="left", padx=10)
        
        self.rep_text = tk.Text(tab, height=20, font=("Arial", 10))
        self.rep_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def show_report(self):
        try:
            client_id = int(self.rep_client.get())
            ops = get_client_operations(client_id)
            self.rep_text.delete(1.0, tk.END)
            self.rep_text.insert(tk.END, f"========== ОПЕРАЦИИ КЛИЕНТА ID {client_id} ==========\n\n")
            if not ops:
                self.rep_text.insert(tk.END, "Операций не найдено.\n")
            for op in ops:
                self.rep_text.insert(tk.END, f"📅 {op[2]}  |  {op[0]}  |  {op[1]:,.2f} руб.\n")
        except:
            messagebox.showerror("Ошибка", "Введите корректный ID клиента")

# ============================================================
# ОКНО АВТОРИЗАЦИИ
# ============================================================

class LoginWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Авторизация - BankClientIS")
        self.window.geometry("400x250")
        self.window.resizable(False, False)
        
        # Центрируем окно
        self.window.eval('tk::PlaceWindow . center')
        
        tk.Label(self.window, text="Вход в банковскую систему", font=("Arial", 16, "bold")).pack(pady=20)
        
        tk.Label(self.window, text="Логин:", font=("Arial", 12)).pack(pady=5)
        self.login_entry = tk.Entry(self.window, width=25, font=("Arial", 12))
        self.login_entry.pack(pady=5)
        
        tk.Label(self.window, text="Пароль:", font=("Arial", 12)).pack(pady=5)
        self.password_entry = tk.Entry(self.window, show="*", width=25, font=("Arial", 12))
        self.password_entry.pack(pady=5)
        
        tk.Button(self.window, text="Войти", command=self.login, bg="#0055A4", fg="white", font=("Arial", 12), width=15).pack(pady=20)
        
        # Подсказка
        tk.Label(self.window, text="admin / admin123 | manager / manager123 | user / user123", font=("Arial", 8), fg="gray").pack()
        
        self.window.mainloop()
    
    def login(self):
        login = self.login_entry.get()
        password = self.password_entry.get()
        role = check_user(login, password)
        if role:
            self.window.destroy()
            BankApp(login, role)
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

# ============================================================
# ЗАПУСК
# ============================================================

if __name__ == "__main__":
    create_tables()
    LoginWindow()
