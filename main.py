from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from database import Database

app = FastAPI(title="Bookstore Management API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = Database()

class BookCreate(BaseModel):
    title: str
    author: str
    genre: str
    price: float
    stock: int
    isbn: Optional[str] = None
    description: Optional[str] = None

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    isbn: Optional[str] = None
    description: Optional[str] = None

class OrderCreate(BaseModel):
    book_id: int
    quantity: int
    customer_name: str
    customer_email: Optional[str] = None

class OrderStatusUpdate(BaseModel):
    status: str

@app.get("/")
def read_root():
    return {"message": "Welcome to Bookstore Management API"}

@app.post("/books/")
def create_book(book: BookCreate):
    try:
        new_book = db.add_book(
            title=book.title,
            author=book.author,
            genre=book.genre,
            price=book.price,
            stock=book.stock,
            isbn=book.isbn,
            description=book.description
        )
        return {"message": "Book created successfully", "book": new_book}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/books/")
def get_books(search: Optional[str] = None, genre: Optional[str] = None):
    books = db.get_books(search=search, genre=genre)
    return {"books": books}

@app.get("/books/{book_id}")
def get_book(book_id: int):
    book = db.get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"book": book}

@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookUpdate):
    updated_book = db.update_book(book_id, **book.dict(exclude_unset=True))
    if not updated_book:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"message": "Book updated successfully", "book": updated_book}

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    deleted = db.delete_book(book_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"message": "Book deleted successfully"}

@app.post("/orders/")
def create_order(order: OrderCreate):
    try:
        new_order = db.create_order(
            book_id=order.book_id,
            quantity=order.quantity,
            customer_name=order.customer_name,
            customer_email=order.customer_email
        )
        if not new_order:
            raise HTTPException(status_code=404, detail="Book not found")
        return {"message": "Order created successfully", "order": new_order}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/orders/")
def get_orders(status: Optional[str] = None):
    orders = db.get_orders(status=status)
    return {"orders": orders}

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, status_update: OrderStatusUpdate):
    updated_order = db.update_order_status(order_id, status_update.status)
    if not updated_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order status updated successfully", "order": updated_order}

@app.get("/genres/")
def get_genres():
    genres = db.get_all_genres()
    return {"genres": genres}