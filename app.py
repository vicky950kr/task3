from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant.db'
db = SQLAlchemy(app)

# 1. Models (Task Point 2)
class MenuItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, default=100)

class Table(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, unique=True)
    is_available = db.Column(db.Boolean, default=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('menu_item.id'))
    quantity = db.Column(db.Integer)

class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    table_id = db.Column(db.Integer, db.ForeignKey('table.id'))
    customer_name = db.Column(db.String(100))

# Database Setup & Initial Data
with app.app_context():
    db.create_all()
    if not MenuItem.query.first():
        db.session.add(MenuItem(name="Burger", price=150.0))
        db.session.add(Inventory(item_name="Burger Patty", quantity=50))
        db.session.add(Table(number=1, is_available=True))
        db.session.add(Table(number=2, is_available=True))
        db.session.commit()

# 2. Logic & APIs (Task Point 3 & 4)

@app.route('/')
def dashboard():
    menu = MenuItem.query.all()
    tables = Table.query.all()
    inventory = Inventory.query.all()
    return render_template('dashboard.html', menu=menu, tables=tables, inventory=inventory)

@app.route('/place_order', methods=['POST'])
def place_order():
    item_id = request.form.get('item_id')
    # Inventory Auto-Update Logic
    inv = Inventory.query.first() # Simplification: Assuming all menu items use same stock
    if inv.quantity > 0:
        new_order = Order(item_id=item_id, quantity=1)
        inv.quantity -= 1 # Auto-update
        db.session.add(new_order)
        db.session.commit()
        flash("Order Placed & Inventory Updated!")
    else:
        flash("Out of Stock!")
    return redirect(url_for('dashboard'))

@app.route('/reserve_table', methods=['POST'])
def reserve_table():
    table_id = request.form.get('table_id')
    table = Table.query.get(table_id)
    # Table Availability Check Logic
    if table.is_available:
        table.is_available = False
        res = Reservation(table_id=table_id, customer_name="Vicky")
        db.session.add(res)
        db.session.commit()
        flash(f"Table {table.number} Reserved!")
    else:
        flash("Table already reserved!")
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
