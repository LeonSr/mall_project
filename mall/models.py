from decimal import Decimal
from mall import db

class Floor(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    name = db.Column(db.String(50) , nullable=False)

    rental_units = db.relationship("RentalUnit" , back_populates="floor", cascade="all, delete-orphan")

class RentalUnit(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    unit_number = db.Column(db.String(50) , nullable=False)
    floor_id = db.Column(db.Integer , db.ForeignKey("floor.id") , nullable=False)
    floor = db.relationship("Floor", back_populates="rental_units")
    contracts = db.relationship("Contract",back_populates="unit")
    

class User(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    username = db.Column(db.String(30) , nullable=False , unique=True )
    email = db.Column(db.String(150) , nullable=False , unique=True )
    hashed_password = db.Column(db.String(255) , nullable=False )
    role = db.Column(db.String(30) , nullable=False)


class Contract(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    renter_name = db.Column(db.String(100),nullable=False)
    renter_phone = db.Column(db.String(100),nullable=False)
    unit_id = db.Column(db.Integer,db.ForeignKey("rental_unit.id"),nullable=False)
    months_to_rent = db.Column(db.Integer,nullable=False)
    start_date = db.Column(db.Date,nullable=False)
    end_date = db.Column(db.Date,nullable=True)
    monthly_rent = db.Column(db.Numeric(12, 2),nullable=False)
    unit = db.relationship("RentalUnit",back_populates="contracts")
    due_rents = db.relationship("DueRent",back_populates="contract",cascade="all, delete-orphan")


class DueRent(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    contract_id = db.Column(db.Integer,db.ForeignKey("contract.id"),nullable=False)
    due_date = db.Column(db.Date,nullable=False)
    amount=db.Column(db.Numeric(12, 2),nullable=False)
    status = db.Column(db.String(20), nullable=False,default="unpaid")
    paid_amount = db.Column(db.Numeric(12, 2),nullable=False, default=Decimal("0.00"))
    contract = db.relationship("Contract", back_populates="due_rents")
    payments = db.relationship("Payment",back_populates="due_rent",cascade="all, delete-orphan")
    
    @property
    def remaining_amount(self):
        return self.amount - self.paid_amount


class Payment(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    due_rent_id = db.Column(db.Integer,db.ForeignKey("due_rent.id"),nullable=False)
    payment_date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    due_rent = db.relationship("DueRent", back_populates="payments")
    discription = db.Column(db.String(500),nullable=True)




