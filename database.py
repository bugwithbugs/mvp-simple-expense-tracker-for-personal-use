import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE_PATH = os.environ.get('DATABASE_PATH', 'expenses.db')

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category_id INTEGER NOT NULL REFERENCES categories(id),
            note TEXT,
            date_created DATE NOT NULL,
            user_id INTEGER NOT NULL REFERENCES users(id)
        )
    ''')
    
    cur.execute('SELECT COUNT(*) as count FROM categories')
    if cur.fetchone()['count'] == 0:
        categories = [
            'Food',
            'Transport',
            'Entertainment',
            'Utilities',
            'Healthcare',
            'Other'
        ]
        for cat in categories:
            cur.execute('INSERT INTO categories (name) VALUES (?)', (cat,))
    
    conn.commit()
    conn.close()

def get_categories():
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute('SELECT id, name FROM categories ORDER BY name').fetchall()
    conn.close()
    return rows

def get_user_by_username(username):
    conn = get_db()
    cur = conn.cursor()
    row = cur.execute('SELECT id, username, password_hash FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    return row

def create_user(username, password):
    password_hash = generate_password_hash(password)
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, password_hash))
        conn.commit()
        user_id = cur.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)

def insert_expense(user_id, amount, category_id, note, date_str=None):
    if date_str is None:
        date_str = datetime.now().strftime('%Y-%m-%d')
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO expenses (amount, category_id, note, date_created, user_id) VALUES (?, ?, ?, ?, ?)',
        (amount, category_id, note, date_str, user_id)
    )
    conn.commit()
    conn.close()

def get_weekly_expenses(user_id):
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    start_date = week_ago.strftime('%Y-%m-%d')
    end_date = today.strftime('%Y-%m-%d')
    
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute('''
        SELECT e.id, e.amount, c.name as category_name, e.note, e.date_created
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        WHERE e.date_created >= ? AND e.date_created <= ? AND e.user_id = ?
        ORDER BY e.date_created DESC
    ''', (start_date, end_date, user_id)).fetchall()
    conn.close()
    return rows

def get_weekly_summary(user_id):
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    start_date = week_ago.strftime('%Y-%m-%d')
    end_date = today.strftime('%Y-%m-%d')
    
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute('''
        SELECT c.name as category_name, SUM(e.amount) as total
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        WHERE e.date_created >= ? AND e.date_created <= ? AND e.user_id = ?
        GROUP BY c.name
        ORDER BY total DESC
    ''', (start_date, end_date, user_id)).fetchall()
    conn.close()
    return rows

init_db()