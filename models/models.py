from config import db
from datetime import datetime


class User(db.Model):
    _tablename_ ='user'
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    username=db.Column(db.String(80),unique=True,nullable=False)
    fullname=db.Column(db.String(200),nullable=False)
    user_address=db.Column(db.String(400),nullable=False)
    pincode=db.Column(db.String(6),nullable=False)
    password=db.Column(db.String(100),nullable=False)
    is_he_admin=db.Column(db.Boolean,default=False)

class Parking_lot(db.Model):
    __tablename__='parking_lot'
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    prime_location=db.Column(db.String,nullable=False)
    price=db.Column(db.Integer,nullable=False)
    address=db.Column(db.String,nullable=False)
    pincode=db.Column(db.Integer,nullable=False)
    max_spots=db.Column(db.Integer,nullable=False)
    spots = db.relationship('Parking_spot', backref='lot', cascade="all, delete-orphan")

class Parking_spot(db.Model):
    __tablename__='parking_spot'
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'))
    status = db.Column(db.String(1), default='A')  # A=Available, O=Occupied
    

    
class Reservation(db.Model):
    __tablename__='reservation'
    id = db.Column(db.Integer, primary_key=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    parking_time = db.Column(db.DateTime, default=datetime.now)
    leaving_time = db.Column(db.DateTime, nullable=True)
    cost = db.Column(db.Float, nullable=True)
    vehicle=db.Column(db.String , nullable=False)
    total_cost=db.Column(db.Float,nullable=True)
    spot = db.relationship('Parking_spot', backref='reservations')
    
