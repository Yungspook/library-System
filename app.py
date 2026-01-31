from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime, timedelta
import sqlite3

app = Flask(__name__)
DB_NAME = 'library.db'

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            price REAL NOT NULL,
            total_copies INTEGER NOT NULL,
            available_copies INTEGER NOT NULL,
            isbn TEXT UNIQUE
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            borrower_name TEXT NOT NULL,
            loan_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            returned INTEGER DEFAULT 0,
            FOREIGN KEY (book_id) REFERENCES books (id)
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db()
    books = conn.execute('SELECT * FROM books').fetchall()
    conn.close()
    
    book_stats = []
    for book in books:
        conn = get_db()
        active_loans = conn.execute(
            'SELECT * FROM loans WHERE book_id = ? AND returned = 0',
            (book['id'],)
        ).fetchall()
        conn.close()
        
        lent_out = len(active_loans)
        due_dates = [loan['due_date'] for loan in active_loans]
        
        book_stats.append({
            'id': book['id'],
            'title': book['title'],
            'author': book['author'],
            'price': book['price'],
            'total_copies': book['total_copies'],
            'available_copies': book['available_copies'],
            'lent_out': lent_out,
            'due_dates': due_dates,
            'isbn': book['isbn']
        })
    
    return render_template('index.html', books=book_stats)

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        price = float(request.form['price'])
        total_copies = int(request.form['total_copies'])
        isbn = request.form.get('isbn', None)
        
        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO books (title, author, price, total_copies, available_copies, isbn) VALUES (?, ?, ?, ?, ?, ?)',
                (title, author, price, total_copies, total_copies, isbn)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return 'ISBN already exists!'
        conn.close()
        
        return redirect(url_for('index'))
    
    return render_template('add_book.html')

@app.route('/loan_book/<int:book_id>', methods=['GET', 'POST'])
def loan_book(book_id):
    conn = get_db()
    book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    
    if book['available_copies'] <= 0:
        conn.close()
        return 'No copies available'
    
    if request.method == 'POST':
        borrower_name = request.form['borrower_name']
        loan_date = datetime.now()
        due_date = loan_date + timedelta(days=14)
        
        conn.execute(
            'INSERT INTO loans (book_id, borrower_name, loan_date, due_date) VALUES (?, ?, ?, ?)',
            (book_id, borrower_name, loan_date.strftime('%Y-%m-%d'), due_date.strftime('%Y-%m-%d'))
        )
        conn.execute(
            'UPDATE books SET available_copies = available_copies - 1 WHERE id = ?',
            (book_id,)
        )
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    conn.close()
    return render_template('loan_book.html', book=book)

@app.route('/return_book/<int:loan_id>')
def return_book(loan_id):
    conn = get_db()
    loan = conn.execute('SELECT * FROM loans WHERE id = ?', (loan_id,)).fetchone()
    
    if loan:
        conn.execute('UPDATE loans SET returned = 1 WHERE id = ?', (loan_id,))
        conn.execute('UPDATE books SET available_copies = available_copies + 1 WHERE id = ?', (loan['book_id'],))
        conn.commit()
    
    conn.close()
    return redirect(url_for('index'))

@app.route('/loans')
def loans():
    conn = get_db()
    loans = conn.execute('''
        SELECT loans.*, books.title, books.author 
        FROM loans 
        JOIN books ON loans.book_id = books.id 
        WHERE loans.returned = 0
        ORDER BY loans.due_date ASC
    ''').fetchall()
    conn.close()
    
    return render_template('loans.html', loans=loans)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
