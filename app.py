import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from database import (
    get_categories, insert_expense, get_weekly_expenses, get_weekly_summary,
    init_db, get_user_by_username, create_user, verify_password
)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    from database import get_db
    conn = get_db()
    cur = conn.cursor()
    row = cur.execute('SELECT id, username FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    if row:
        return User(row['id'], row['username'])
    return None

init_db()

@app.route('/')
@login_required
def index():
    categories = get_categories()
    expenses = get_weekly_expenses(current_user.id)
    summary = get_weekly_summary(current_user.id)
    
    grand_total = sum(row['total'] for row in summary) if summary else 0
    
    return render_template('index.html', 
                         categories=categories,
                         expenses=expenses,
                         summary=summary,
                         grand_total=grand_total)

@app.route('/add-expense', methods=['POST'])
@login_required
def add_expense():
    amount_str = request.form.get('amount', '').strip()
    category_id_str = request.form.get('category_id', '').strip()
    note = request.form.get('note', '').strip()
    
    if not amount_str:
        flash('Amount is required', 'error')
        return redirect(url_for('index'))
    
    if not category_id_str:
        flash('Category must be selected', 'error')
        return redirect(url_for('index'))
    
    try:
        amount = float(amount_str)
    except ValueError:
        flash('Amount must be a valid number', 'error')
        return redirect(url_for('index'))
    
    if amount <= 0:
        flash('Amount must be greater than 0', 'error')
        return redirect(url_for('index'))
    
    try:
        category_id = int(category_id_str)
    except ValueError:
        flash('Invalid category', 'error')
        return redirect(url_for('index'))
    
    insert_expense(current_user.id, amount, category_id, note if note else None)
    flash('Expense added successfully', 'success')
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username:
            flash('Username is required', 'error')
            return redirect(url_for('login'))
        
        if not password:
            flash('Password is required', 'error')
            return redirect(url_for('login'))
        
        user_row = get_user_by_username(username)
        
        if user_row and verify_password(user_row['password_hash'], password):
            user = User(user_row['id'], user_row['username'])
            login_user(user)
            flash('Logged in successfully', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)