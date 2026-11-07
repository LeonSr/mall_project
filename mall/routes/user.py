from mall import app,db,bcrypt
from mall.models import User
from datetime import date
from mall.decorators import admin_or_owner_required,owner_required
from flask import render_template,request,flash,redirect,url_for
from sqlalchemy import or_


@app.route('/users')
@owner_required()
def users():
    users = User.query.order_by(User.id.asc()).all()
    return render_template("users.html",users = users)

@app.route('/add-user',methods=['GET','POST'])
@owner_required()
def add_user():
    if request.method == "GET":
        return render_template("add_user.html")
    elif request.method == "POST":
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
        existing_user = User.query.filter(
            or_(
                User.username == username,
                User.email == email
            )
        ).first()
        if existing_user:
            flash("User already exist.","error")
            return redirect(url_for('add_user'))
        user = User(username=username,email=email,hashed_password=hashed_password,role=role)
        db.session.add(user)
        db.session.commit()
        flash("User has been created",'success')
        return redirect(url_for('users'))

    

@app.route('/edit-user/<int:user_id>',methods=["GET","POST"])
@owner_required()
def edit_user(user_id):
    if request.method == 'GET':
        user = User.query.filter_by(id=user_id).first_or_404()
        return render_template(
            "edit_user.html",
            user = user
        )
    elif request.method == 'POST':
        user = User.query.filter_by(id=user_id).first_or_404()
        username = request.form['username']
        user.username = username
        email = request.form['email']
        user.email = email
        user.role = request.form['role']
        new_password = request.form['password']
        existing_user = User.query.filter(
            User.id != user.id,
            or_(
                User.username == username,
                User.email == email
            )
        ).first()
        if existing_user:
            flash("Username or email already exists.", "error")
            return redirect(url_for("edit_user", user_id=user.id))
        
        if new_password:
            user.hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        db.session.commit()
        flash("User has benn edited.","success")
        return redirect(url_for('users'))

    
        
@app.route('/delete-user/<int:user_id>',methods=['POST'])
@owner_required()
def delete_user(user_id):
    user = User.query.filter_by(id=user_id).first_or_404()
    db.session.delete(user)
    db.session.commit()
    flash("the User has been deleted",'success')
    return redirect(url_for('users'))