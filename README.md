# Library Management System

A web-based library management system built with Flask and SQLite.

## Features

- **View Books**: See all books in the library with total copies, available copies, lent out count, and prices
- **Add Books**: Add new books to the library with title, author, price, total copies, and optional ISBN
- **Loan Books**: Lend books to borrowers with automatic 14-day due dates
- **Return Books**: Track and process book returns
- **Dashboard**: View statistics including total books, available books, lent out books, and total value
- **Active Loans**: View all active loans with due dates and status

## Installation

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the application:
   ```
   python app.py
   ```

3. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

## Database

The system uses SQLite database (`library.db`) which is automatically created on first run.

## Routes

- `/` - Home page with book collection and statistics
- `/add_book` - Add a new book to the library
- `/loan_book/<id>` - Loan a book to a borrower
- `/return_book/<id>` - Return a borrowed book
- `/loans` - View all active loans
