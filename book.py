from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# ---------------------- CONFIG ----------------------
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ---------------------- MODEL ----------------------
class Book(db.Model):
    __tablename__ = 'books_table'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)

# Create DB file if not exists
with app.app_context():  
    db.create_all()

# ---------------------- ROUTES ----------------------

# 1. CREATE BOOK
@app.route("/books", methods=["POST"])
def add_book():
    data = request.json

    if not data or not all(k in data for k in ("title", "author", "price")):
        return jsonify({"error": "Missing required fields"}), 400

    new_book = Book(
        title=data["title"],
        author=data["author"],
        price=float(data["price"]),
        quantity=data.get("quantity", 0),
    )
    db.session.add(new_book)
    db.session.commit()

    return jsonify({"message": "Book added", "book_id": new_book.id}), 201


# 2. GET ALL BOOKS (WITH FILTERS)
@app.route("/books", methods=["GET"])
def get_books():
    query = Book.query

    title = request.args.get("title")
    author = request.args.get("author")

    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))

    books = query.all()

    return jsonify([
        {"id": b.id, "title": b.title, "author": b.author, "price": b.price, "quantity": b.quantity}
        for b in books
    ])


# 3. GET SINGLE BOOK
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(
        {"id": book.id, "title": book.title, "author": book.author,
         "price": book.price, "quantity": book.quantity}
    )


# 4. UPDATE BOOK
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404

    data = request.json

    if "title" in data:
        book.title = data["title"]
    if "author" in data:
        book.author = data["author"]
    if "price" in data:
        book.price = float(data["price"])
    if "quantity" in data:
        book.quantity = int(data["quantity"])

    db.session.commit()

    return jsonify({"message": "Book updated"})


# 5. DELETE BOOK
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404

    db.session.delete(book)
    db.session.commit()

    return jsonify({"message": "Book deleted"})


# ---------------------- MAIN ----------------------
app.run(debug=True)
