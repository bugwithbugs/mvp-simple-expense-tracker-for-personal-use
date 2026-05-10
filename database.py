import sqlite3
import os
from datetime import datetime, timedelta

DATABASE_PATH = os.environ.get('DATABASE_PATH', 'expenses.db')

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    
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
            date_created DATE NOT NULL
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

def insert_expense(amount, category_id, note, date_str=None):
    if date_str is None:
        date_str = datetime.now().strftime('%Y-%m-%d')
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO expenses (amount, category_id, note, date_created) VALUES (?, ?, ?, ?)',
        (amount, category_id, note, date_str)
    )
    conn.commit()
    conn.close()

def get_weekly_expenses():
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    start_date = week_ago.strftime('%Y-%m-%d')
    end_date = today.strftime('%Y-%m-%d')
    
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute('''
        SELECT e.id, e.amount, c.name as category, e.note, e.date_created
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        WHERE e.date_created >= ? AND e.date_created <= ?
        ORDER BY e.date_created DESC
    ''', (start_date, end_date)).fetchall()
    conn.close()
    return rows

def get_weekly_summary():
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    start_date = week_ago.strftime('%Y-%m-%d')
    end_date = today.strftime('%Y-%m-%d')
    
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute('''
        SELECT c.name as category, SUM(e.amount) as total
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        WHERE e.date_created >= ? AND e.date_created <= ?
        GROUP BY c.name
        ORDER BY total DESC
    ''', (start_date, end_date)).fetchall()
    conn.close()
    return rows

init_db()