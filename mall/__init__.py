from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mall.db'
app.config['SECRET_KEY'] = "secretkey"
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
app.config['JWT_SECRET_KEY'] = 'superduperkey'
jwt = JWTManager(app)


from mall.models import User

@app.cli.command()
def create_owner():
    username = "admin"
    email = "admin@mall.com"
    password = "admin"
    existing_user = User.query.filter_by(username=username).first()

    if existing_user:
        print("Owner already exist!")
        return
    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
    owner = User(username = username, email = email , hashed_password=hashed_password,role="owner")
    db.session.add(owner)
    db.session.commit()
    print('owner has been created!')



@jwt.unauthorized_loader
def missing_token(error):
    return {'error':"Token is missing."},401

@jwt.invalid_token_loader
def invalid_token(error):
    return {'error':"Token is invalid."},422

@jwt.expired_token_loader
def expired_token(jwt_header,jwt_payload):
    return {'error':'Token has expired.'},401


from mall.routes import *