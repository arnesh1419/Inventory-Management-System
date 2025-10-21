from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship, backref
from flask_sqlalchemy import SQLAlchemy
from app import db
from datetime import datetime






class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key = True)
    product_name = db.Column(db.String(100), nullable = False, unique = True)
    # quantity = db.Column(db.Integer)
    inventories = db.relationship('Inventory', backref = 'product', lazy = True)
    movements = db.relationship('ProductMovement', backref = 'product', lazy = True)



class Location(db.Model):
    __tablename__ = 'locations'
    id = db.Column(db.Integer, primary_key = True)
    location_name = db.Column(db.String(100), nullable = False, unique = True)
    # product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    # quantity = db.Column(db.Integer)

    # relationship to inventory
    inventories = db.relationship('Inventory', backref = 'location', lazy = True)


class Inventory(db.Model):
    __tablename__ = 'inventory'
    id = db.Column(db.Integer, primary_key = True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable = False)
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable = False)
    quantity = db.Column(db.Integer, default = 0, nullable = False)



class ProductMovement(db.Model):
    __tablename__ = 'movements'
    id = db.Column('movement_id', db.Integer, primary_key = True)
    from_location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable = False)
    to_location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable = False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable = False)
    quantity = db.Column(db.Integer, nullable = False)
    time_stamp = db.Column(db.DateTime, default = datetime.utcnow, nullable = False)

# relationships to get location names(2 fk can confuse so specified)
    from_location = db.relationship('Location', foreign_keys = [from_location_id])
    to_location = db.relationship('Location', foreign_keys = [to_location_id])



