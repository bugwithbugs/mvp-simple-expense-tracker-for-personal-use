import os
from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_categories, insert_expense, get_weekly_expenses, get_weekly_summary, init_db

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key')

init_db()

@app.route('/')
def index():
    categories = get_categories()
    expenses = get_weekly_expenses()
    summary = get_weekly_summary()
    
    grand_total = sum(row['total'] for row in summary) if summary else 0
    
    return render_template('index.html', 
                         categories=categories,
                         expenses=expenses,
                         summary=summary,
                         grand_total=grand_total)

@app.route('/add-expense', methods=['POST'])
def add_expense():
    amount_str = request.form.get('amount', '').strip()
    category_id_str = request.form.get('category_id', '').strip()
    note = request.form.get('note', '').strip()
    
    if not amount_str:
        flash('Amount is required')
        return redirect(url_for('index'))
    
    if not category_id_str:
        flash('Category must be selected')
        return redirect(url_for('index'))
    
    try:
        amount = float(amount_str)
    except ValueError:
        flash('Amount must be a valid number')
        return redirect(url_for('index'))
    
    if amount <= 0:
        flash('Amount must be greater than 0')
        return redirect(url_for('index'))
    
    try:
        category_id = int(category_id_str)
    except ValueError:
        flash('Invalid category')
        return redirect(url_for('index'))
    
    insert_expense(amount, category_id, note if note else None)
    flash('Expense added successfully')
    return redirect(url_for('index'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)