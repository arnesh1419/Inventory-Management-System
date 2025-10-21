from flask import render_template, request, redirect, url_for, Blueprint, jsonify, Response
from app import app, db
from app.models import Product, Location, Inventory, ProductMovement
from datetime import datetime
import re

api = Blueprint('api', __name__)



# home page
@app.route('/')
def home():
    locations = Location.query.all()
    return render_template('home.html', locations=locations)



# view products in a location
@api.route('/location/<int:location_id>')
def location_detail(location_id):
    location = Location.query.get_or_404(location_id)
    inventories = Inventory.query.filter_by(location_id=location.id).all()
    products = Product.query.all()
    return render_template('location.html', location=location, inventories=inventories, products=products)


# add new product
@api.route('/api/add_product/<int:location_id>', methods=["POST"])
def add_product(location_id):
    try:
        data = request.get_json()
        product_name = data.get('product_name', '').strip()
        quantity = int(data.get('quantity', 0))

        if not product_name or quantity <= 0:
            return jsonify({"success": False, "error": "Invalid product name or quantity"}), 400

        location = Location.query.get_or_404(location_id)

        # Check if product already exists
        product = Product.query.filter_by(product_name=product_name).first()
        if not product:
            product = Product(product_name=product_name)
            db.session.add(product)
            db.session.commit()

        # Add or update inventory
        inventory = Inventory.query.filter_by(product_id=product.id, location_id=location.id).first()
        if inventory:
            inventory.quantity += quantity
        else:
            inventory = Inventory(product_id=product.id, location_id=location.id, quantity=quantity)
            db.session.add(inventory)

        db.session.commit()

        return jsonify({
            "success": True,
            "product_name": product.product_name,
            "quantity": inventory.quantity,
            "inventory_id": inventory.id
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500



# update product
@api.route('/api/update_product/<int:inventory_id>', methods=["PUT"])
def update_product(inventory_id):
    try:
        data = request.get_json()
        inventory = Inventory.query.get_or_404(inventory_id)

        product_name = data.get('product_name', '').strip()
        quantity = data.get('quantity')

        # Validate product name
        name_regex = r'^[a-zA-Z0-9\s\-_]+$'
        if not product_name or not re.match(name_regex, product_name):
            return jsonify({"success": False, "error": "Invalid product name"}), 400

        # Validate quantity
        try:
            quantity = int(quantity)
            if quantity <= 0:
                return jsonify({"success": False, "error": "Quantity must be greater than 0"}), 400
        except ValueError:
            return jsonify({"success": False, "error": "Quantity must be a number"}), 400

        inventory.product.product_name = product_name
        inventory.quantity = quantity
        db.session.commit()

        return jsonify({"success": True, "product_name": product_name, "quantity": quantity})

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# move product
@api.route('/api/move_product/<int:inventory_id>', methods=["POST"])
def move_product(inventory_id):
    try:
        data = request.get_json()
        to_location_id = int(data.get('to_location_id', 0))
        quantity = int(data.get('quantity', 0))

        from_inventory = Inventory.query.get_or_404(inventory_id)
        to_location = Location.query.get_or_404(to_location_id)

        # Validation checks
        if from_inventory.location_id == to_location_id:
            return jsonify({"success": False, "message": "Cannot move product to the same location."}), 400

        if quantity <= 0 or quantity > from_inventory.quantity:
            return jsonify({"success": False, "message": "Invalid quantity."}), 400

        # Update quantities
        from_inventory.quantity -= quantity

        to_inventory = Inventory.query.filter_by(
            product_id=from_inventory.product_id,
            location_id=to_location_id
        ).first()

        if to_inventory:
            to_inventory.quantity += quantity
        else:
            to_inventory = Inventory(product_id=from_inventory.product_id, location_id=to_location_id, quantity=quantity)
            db.session.add(to_inventory)

        # Record movement
        move = ProductMovement(
            from_location_id=from_inventory.location_id,
            to_location_id=to_location_id,
            product_id=from_inventory.product_id,
            quantity=quantity
        )
        db.session.add(move)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": f"Moved {quantity} units of '{from_inventory.product.product_name}' to {to_location.location_name}",
            "remaining_qty": from_inventory.quantity
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500


# product movement history
@api.route('/api/movement_details')
def movement_details():
    movements = ProductMovement.query.order_by(ProductMovement.time_stamp.desc()).all()
    return render_template('movement.html', movements=movements)


# product balance
@api.route('/api/product_balance')
def product_balance():
    inventories = Inventory.query.all()
    return render_template('balance.html', inventories=inventories)


# csv reports
@api.route('/api/generate_csv_report', methods=['GET'])
def generate_csv_report():
    try:
        inventories = Inventory.query.all()
        csv_data = "Product,Location,Quantity\n"
        for inv in inventories:
            csv_data += f"{inv.product.product_name},{inv.location.location_name},{inv.quantity}\n"

        response = Response(csv_data, content_type='text/csv')
        response.headers['Content-Disposition'] = 'attachment; filename=product_balance_report.csv'
        return response

    except Exception as e:
        return render_template('error.html', error=str(e))


@api.route('/api/generate_csv_movement_report', methods=['GET'])
def generate_csv_movement_report():
    try:
        movements = ProductMovement.query.all()
        csv_data = "Product,From Warehouse,To Warehouse,Qty Moved,Timestamp\n"
        for m in movements:
            timestamp = m.time_stamp.strftime('%Y-%m-%d %H:%M:%S') if m.time_stamp else "N/A"
            csv_data += f"{m.product.product_name},{m.from_location.location_name},{m.to_location.location_name},{m.quantity},{timestamp}\n"

        response = Response(csv_data, content_type='text/csv')
        response.headers['Content-Disposition'] = 'attachment; filename=product_movement_report.csv'
        return response

    except Exception as e:
        return render_template('error.html', error=str(e))


# get locations(dropdown)
@api.route('/api/locations')
def get_locations():
    locations = Location.query.all()
    data = [{"id": loc.id, "location_name": loc.location_name} for loc in locations]
    return jsonify(data)


# add location in home
@api.route('/api/add_location', methods=["POST"])
def add_location():
    try:
        data = request.get_json()
        location_name = data.get('location_name', '').strip()

        # Validate location name
        name_regex = r'^[a-zA-Z0-9\s\-_]+$'
        if not location_name or not re.match(name_regex, location_name):
            return jsonify({"success": False, "error": "Invalid location name"}), 400

        # Check duplicate
        if Location.query.filter_by(location_name=location_name).first():
            return jsonify({"success": False, "error": "Location already exists"}), 400

        location = Location(location_name=location_name)
        db.session.add(location)
        db.session.commit()

        return jsonify({"success": True, "location_name": location.location_name, "id": location.id})

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# update location
@api.route('/api/update_location/<int:location_id>', methods=["PUT"])
def update_location(location_id):
    try:
        data = request.get_json()
        location_name = data.get('location_name', '').strip()

        name_regex = r'^[a-zA-Z0-9\s\-_]+$'
        if not location_name or not re.match(name_regex, location_name):
            return jsonify({"success": False, "error": "Invalid location name"}), 400

        location = Location.query.get_or_404(location_id)
        location.location_name = location_name
        db.session.commit()

        return jsonify({"success": True, "location_name": location_name})

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
