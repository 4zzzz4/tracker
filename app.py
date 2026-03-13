import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# ПОЛУЧАЕМ ПАПКУ ГДЕ ЛЕЖИТ app.py
BASEDIR = os.path.abspath(os.path.dirname(__file__))

# БАЗА ДАННЫХ БУДЕТ В ЭТОЙ ЖЕ ПАПКЕ
DB_PATH = os.path.join(BASEDIR, 'finance.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + DB_PATH
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(f"📁 Папка с программой: {BASEDIR}")
print(f"🗄️  База данных будет здесь: {DB_PATH}")

db = SQLAlchemy(app)

# Модель базы данных
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'income' или 'expense'
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    date = db.Column(db.DateTime, default=datetime.utcnow)

# Создание таблиц
with app.app_context():
    db.create_all()
    print("✅ База данных создана/проверена")

@app.route('/')
def index():
    transactions = Transaction.query.order_by(Transaction.date.desc()).all()
    
    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    balance = total_income - total_expense
    
    return render_template('index.html', 
                         transactions=transactions,
                         total_income=total_income,
                         total_expense=total_expense,
                         balance=balance)

@app.route('/add', methods=['GET', 'POST'])
def add_transaction():
    if request.method == 'POST':
        try:
            amount = float(request.form['amount'])
            type = request.form['type']
            category = request.form['category']
            description = request.form['description']
            
            transaction = Transaction(
                amount=amount,
                type=type,
                category=category,
                description=description
            )
            
            db.session.add(transaction)
            db.session.commit()
            
            flash('Транзакция успешно добавлена!', 'success')
            return redirect(url_for('index'))
            
        except ValueError:
            flash('Ошибка: введите корректную сумму', 'error')
        except Exception as e:
            flash(f'Ошибка: {str(e)}', 'error')
    
    return render_template('add_transaction.html')

@app.route('/delete/<int:id>')
def delete_transaction(id):
    transaction = Transaction.query.get_or_404(id)
    try:
        db.session.delete(transaction)
        db.session.commit()
        flash('Транзакция удалена', 'success')
    except:
        flash('Ошибка при удалении', 'error')
    
    return redirect(url_for('index'))

@app.route('/filter/<string:type>')
def filter_by_type(type):
    if type == 'all':
        transactions = Transaction.query.order_by(Transaction.date.desc()).all()
    else:
        transactions = Transaction.query.filter_by(type=type).order_by(Transaction.date.desc()).all()
    
    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    balance = total_income - total_expense
    
    return render_template('index.html', 
                         transactions=transactions,
                         total_income=total_income,
                         total_expense=total_expense,
                         balance=balance)

# Добавляем страницу для проверки БД
@app.route('/check-db')
def check_db():
    db_file = DB_PATH
    exists = os.path.exists(db_file)
    size = os.path.getsize(db_file) if exists else 0
    count = Transaction.query.count()
    
    return f"""
    <h2>Проверка базы данных</h2>
    <p><b>Путь:</b> {db_file}</p>
    <p><b>Существует:</b> {exists}</p>
    <p><b>Размер:</b> {size} байт</p>
    <p><b>Количество записей:</b> {count}</p>
    <p><a href="/">Вернуться на главную</a></p>
    """

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 ЗАПУСК ТРЕКЕРА РАСХОДОВ")
    print("="*50)
    print(f"📁 Папка: {BASEDIR}")
    print(f"🗄️  База: {DB_PATH}")
    print(f"🌐 Сайт: http://127.0.0.1:5000")
    print(f"🔍 Проверка БД: http://127.0.0.1:5000/check-db")
    print("="*50 + "\n")
    app.run(debug=True)
