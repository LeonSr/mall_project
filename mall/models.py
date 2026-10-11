from mall import db

class Floor(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    name = db.Column(db.String(50) , nullable=False)

    rental_unit = db.relationship("RentalUnit" , backref="floor", cascade="all, delete-orphan")

class RentalUnit(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    unit_number = db.Column(db.String(50) , nullable=False)
    floor_id = db.Column(db.Integer , db.ForeignKey("floor.id") , nullable=False)



class User(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    username = db.Column(db.String(30) , nullable=False , unique=True )
    email = db.Column(db.String(150) , nullable=False , unique=True )
    hashed_password = db.Column(db.String(255) , nullable=False )
    role = db.Column(db.String(30) , nullable=False)


