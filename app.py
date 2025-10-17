import streamlit as st
import requests
import pandas as pd
from typing import Optional

API_URL = "http://localhost:8000"
response = requests.get(f"{API_URL}/genres/")

st.set_page_config(page_title="Bookstore Management", page_icon="📚", layout="wide")

def get_books(search: Optional[str] = None, genre: Optional[str] = None):
    params = {}
    if search:
        params['search'] = search
    if genre and genre != 'All':
        params['genre'] = genre
    
    response = requests.get(f"{API_URL}/books/", params=params)
    if response.status_code == 200:
        return response.json().get('books', [])
    return []

def get_genres():
    response = requests.get(f"{API_URL}/genres/")
    if response.status_code == 200:
        return ['All'] + response.json().get('genres', [])
    return ['All']

def add_book(title, author, genre, price, stock, isbn=None, description=None):
    data = {
        "title": title,
        "author": author,
        "genre": genre,
        "price": price,
        "stock": stock,
        "isbn": isbn,
        "description": description
    }
    response = requests.post(f"{API_URL}/books/", json=data)
    return response

def update_book(book_id, **kwargs):
    response = requests.put(f"{API_URL}/books/{book_id}", json=kwargs)
    return response

def delete_book(book_id):
    response = requests.delete(f"{API_URL}/books/{book_id}")
    return response

def create_order(book_id, quantity, customer_name, customer_email=None):
    data = {
        "book_id": book_id,
        "quantity": quantity,
        "customer_name": customer_name,
        "customer_email": customer_email
    }
    response = requests.post(f"{API_URL}/orders/", json=data)
    return response

def get_orders(status=None):
    params = {}
    if status and status != 'All':
        params['status'] = status
    
    response = requests.get(f"{API_URL}/orders/", params=params)
    if response.status_code == 200:
        return response.json().get('orders', [])
    return []

def update_order_status(order_id, status):
    response = requests.put(f"{API_URL}/orders/{order_id}/status", json={"status": status})
    return response

st.title("📚 Online Bookstore Management System")

menu = ["Book Inventory", "Orders Management", "Add New Book"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Book Inventory":
    st.header("📖 Book Inventory Management")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        search_term = st.text_input("🔍 Search by title or author", "")
    with col2:
        genres = get_genres()
        selected_genre = st.selectbox("Filter by Genre", genres)
    
    books = get_books(search=search_term if search_term else None, 
                     genre=selected_genre if selected_genre != 'All' else None)
    
    if books:
        st.subheader(f"Total Books: {len(books)}")
        
        for book in books:
            with st.expander(f"📕 {book['title']} by {book['author']}"):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**Genre:** {book['genre']}")
                    st.write(f"**Price:** ${book['price']:.2f}")
                    st.write(f"**Stock:** {book['stock']} units")
                    if book['isbn']:
                        st.write(f"**ISBN:** {book['isbn']}")
                    if book['description']:
                        st.write(f"**Description:** {book['description']}")
                
                with col2:
                    st.write("**Update Stock**")
                    new_stock = st.number_input(
                        "New Stock", 
                        min_value=0, 
                        value=book['stock'], 
                        key=f"stock_{book['id']}"
                    )
                    if st.button("Update Stock", key=f"update_stock_{book['id']}"):
                        response = update_book(book['id'], stock=new_stock)
                        if response.status_code == 200:
                            st.success("Stock updated!")
                            st.rerun()
                        else:
                            st.error("Failed to update stock")
                
                with col3:
                    st.write("**Update Price**")
                    new_price = st.number_input(
                        "New Price", 
                        min_value=0.0, 
                        value=float(book['price']), 
                        key=f"price_{book['id']}"
                    )
                    if st.button("Update Price", key=f"update_price_{book['id']}"):
                        response = update_book(book['id'], price=new_price)
                        if response.status_code == 200:
                            st.success("Price updated!")
                            st.rerun()
                        else:
                            st.error("Failed to update price")
                
                st.divider()
                
                col_delete, col_order = st.columns([1, 1])
                
                with col_delete:
                    if st.button(f"🗑️ Delete Book", key=f"delete_{book['id']}", type="secondary"):
                        response = delete_book(book['id'])
                        if response.status_code == 200:
                            st.success("Book deleted successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to delete book")
                
                with col_order:
                    with st.form(key=f"order_form_{book['id']}"):
                        st.write("**Create Order**")
                        customer_name = st.text_input("Customer Name", key=f"cname_{book['id']}")
                        customer_email = st.text_input("Customer Email (optional)", key=f"cemail_{book['id']}")
                        quantity = st.number_input("Quantity", min_value=1, max_value=book['stock'], value=1, key=f"qty_{book['id']}")
                        
                        if st.form_submit_button("Place Order"):
                            if customer_name:
                                response = create_order(book['id'], quantity, customer_name, customer_email if customer_email else None)
                                if response.status_code == 200:
                                    st.success(f"Order placed! Total: ${quantity * book['price']:.2f}")
                                    st.rerun()
                                else:
                                    error_detail = response.json().get('detail', 'Failed to create order')
                                    st.error(error_detail)
                            else:
                                st.warning("Please enter customer name")
    else:
        st.info("No books found. Add some books to get started!")

elif choice == "Add New Book":
    st.header("➕ Add New Book")
    
    with st.form("add_book_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Book Title*")
            author = st.text_input("Author*")
            genre = st.text_input("Genre*")
            isbn = st.text_input("ISBN (optional)")
        
        with col2:
            price = st.number_input("Price*", min_value=0.0, step=0.01)
            stock = st.number_input("Initial Stock*", min_value=0, step=1)
            description = st.text_area("Description (optional)")
        
        submitted = st.form_submit_button("Add Book", type="primary")
        
        if submitted:
            if title and author and genre and price > 0:
                response = add_book(
                    title=title,
                    author=author,
                    genre=genre,
                    price=price,
                    stock=stock,
                    isbn=isbn if isbn else None,
                    description=description if description else None
                )
                
                if response.status_code == 200:
                    st.success(f"✅ Book '{title}' added successfully!")
                    st.balloons()
                else:
                    error_detail = response.json().get('detail', 'Failed to add book')
                    st.error(f"❌ Error: {error_detail}")
            else:
                st.warning("⚠️ Please fill in all required fields (marked with *)")

elif choice == "Orders Management":
    st.header("📦 Orders Management")
    
    status_filter = st.selectbox("Filter by Status", ['All', 'pending', 'completed', 'cancelled'])
    
    orders = get_orders(status=status_filter if status_filter != 'All' else None)
    
    if orders:
        st.subheader(f"Total Orders: {len(orders)}")
        
        orders_df = pd.DataFrame(orders)
        orders_df = orders_df[['id', 'book_title', 'quantity', 'total_price', 'customer_name', 'customer_email', 'order_date', 'status']]
        orders_df.columns = ['Order ID', 'Book Title', 'Quantity', 'Total Price', 'Customer Name', 'Customer Email', 'Order Date', 'Status']
        
        st.dataframe(orders_df, use_container_width=True)
        
        st.divider()
        st.subheader("Update Order Status")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            order_id = st.number_input("Order ID", min_value=1, step=1)
        with col2:
            new_status = st.selectbox("New Status", ['pending', 'completed', 'cancelled'])
        with col3:
            st.write("")
            st.write("")
            if st.button("Update Status", type="primary"):
                response = update_order_status(order_id, new_status)
                if response.status_code == 200:
                    st.success(f"Order #{order_id} status updated to '{new_status}'")
                    st.rerun()
                else:
                    st.error("Failed to update order status. Check if Order ID exists.")
        
        st.divider()
        
        total_revenue = sum([order['total_price'] for order in orders])
        pending_orders = len([o for o in orders if o['status'] == 'pending'])
        completed_orders = len([o for o in orders if o['status'] == 'completed'])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Revenue", f"${total_revenue:.2f}")
        with col2:
            st.metric("Pending Orders", pending_orders)
        with col3:
            st.metric("Completed Orders", completed_orders)
    else:
        st.info("No orders found.")

st.sidebar.divider()
st.sidebar.info("💡 **Tip:** Use the Book Inventory page to manage books, create orders, and track stock levels. Use Orders Management to view and update order statuses.")