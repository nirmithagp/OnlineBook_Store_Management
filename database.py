import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any

class Database:
    def __init__(self, db_name: str = "bookstore.db"):
        self.db_name = db_name
        self.init_db()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                genre TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                isbn TEXT UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                book_title TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                customer_name TEXT NOT NULL,
                customer_email TEXT,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (book_id) REFERENCES books (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_book(self, title: str, author: str, genre: str, price: float, 
                 stock: int, isbn: Optional[str] = None, description: Optional[str] = None) -> Dict[str, Any]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO books (title, author, genre, price, stock, isbn, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (title, author, genre, price, stock, isbn, description))
            
            conn.commit()
            book_id = cursor.lastrowid
            
            cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
            book = dict(cursor.fetchone())
            conn.close()
            return book
        except Exception as e:
            conn.close()
            raise e
    
    def get_books(self, search: Optional[str] = None, genre: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = 'SELECT * FROM books WHERE 1=1'
        params = []
        
        if search:
            query += ' AND (title LIKE ? OR author LIKE ?)'
            search_term = f'%{search}%'
            params.extend([search_term, search_term])
        
        if genre and genre != 'All':
            query += ' AND genre = ?'
            params.append(genre)
        
        cursor.execute(query, params)
        books = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return books
    
    def get_book_by_id(self, book_id: int) -> Optional[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
        result = cursor.fetchone()
        conn.close()
        
        return dict(result) if result else None
    
    def update_book(self, book_id: int, **kwargs) -> Optional[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        allowed_fields = ['title', 'author', 'genre', 'price', 'stock', 'isbn', 'description']
        update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields and v is not None}
        
        if not update_fields:
            conn.close()
            return None
        
        set_clause = ', '.join([f'{field} = ?' for field in update_fields.keys()])
        values = list(update_fields.values()) + [book_id]
        
        cursor.execute(f'UPDATE books SET {set_clause} WHERE id = ?', values)
        conn.commit()
        
        cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
        result = cursor.fetchone()
        conn.close()
        
        return dict(result) if result else None
    
    def delete_book(self, book_id: int) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    def create_order(self, book_id: int, quantity: int, customer_name: str, 
                     customer_email: Optional[str] = None) -> Optional[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
        book = cursor.fetchone()
        
        if not book:
            conn.close()
            return None
        
        if book['stock'] < quantity:
            conn.close()
            raise ValueError(f"Insufficient stock. Available: {book['stock']}")
        
        total_price = book['price'] * quantity
        
        cursor.execute('''
            INSERT INTO orders (book_id, book_title, quantity, total_price, customer_name, customer_email)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (book_id, book['title'], quantity, total_price, customer_name, customer_email))
        
        cursor.execute('UPDATE books SET stock = stock - ? WHERE id = ?', (quantity, book_id))
        
        conn.commit()
        order_id = cursor.lastrowid
        
        cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
        order = dict(cursor.fetchone())
        conn.close()
        return order
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if status and status != 'All':
            cursor.execute('SELECT * FROM orders WHERE status = ? ORDER BY order_date DESC', (status,))
        else:
            cursor.execute('SELECT * FROM orders ORDER BY order_date DESC')
        
        orders = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return orders
    
    def update_order_status(self, order_id: int, status: str) -> Optional[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE orders SET status = ? WHERE id = ?', (status, order_id))
        conn.commit()
        
        cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
        result = cursor.fetchone()
        conn.close()
        
        return dict(result) if result else None
    
    def get_all_genres(self) -> List[str]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT DISTINCT genre FROM books ORDER BY genre')
        genres = [row['genre'] for row in cursor.fetchall()]
        conn.close()
        return genres