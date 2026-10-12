from mall import app,db,bcrypt
from flask import render_template,request,redirect,url_for,flash,session,jsonify
from mall.models import Floor,RentalUnit,User

from functools import wraps



def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    return db.session.get(User, user_id)

@app.context_processor
def inject_user():
    return dict(current_user = get_current_user())


def owner_required():
    def decorator(func):
        @wraps(func)        
        def wrapper(*args,**kwargs):
            user = get_current_user()

            if user is None:
                flash("Login required","error")
                return redirect(url_for("login"))
            if user.role != "owner":
                flash("Permission required","error")
                return redirect(url_for("home"))

            return func(*args,**kwargs)
        return wrapper
    return decorator

def admin_or_owner_required():
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if user is None or user.role not in ["owner", "admin"]:
                flash("Login required","error")
                return redirect(url_for("login"))

            return func(*args, **kwargs)

        return wrapper
    return decorator



@app.route("/")
def home():

    floors= Floor.query.order_by(Floor.name.asc()).all()
    units = RentalUnit.query.order_by(RentalUnit.unit_number.asc()).all()
    
    current_user = get_current_user()
    print(current_user.username if current_user else "Nobody is logged in")

    return render_template('index.html',floors = floors,units=units)


@app.route("/floor")
@admin_or_owner_required()
def floor():
    floors= Floor.query.order_by(Floor.name.asc()).all()
    
    
    return render_template('floors.html',floors = floors)


@app.route("/floor/<int:floor_id>")
@admin_or_owner_required()
def floor_page(floor_id):
    floor = Floor.query.filter_by(id=floor_id).first_or_404()
    units = RentalUnit.query.filter_by(floor_id=floor_id).all()

    return render_template('units.html',floor = floor, units=units)


@app.route("/add-floor",methods=["GET","POST"])
@admin_or_owner_required()
def add_floor():
    if request.method == "GET":
        return render_template('add_floor.html')
    elif request.method == "POST":
        floor_name = request.form["floor_name"]
        floor = Floor.query.filter(Floor.name.like(f"%{floor_name}%")).first() 

        if floor:
            flash("Floor already exists!", "error")
            return redirect(url_for("floor"))
        else:
            new_floor = Floor(name=floor_name)
            db.session.add(new_floor)
            db.session.commit()
            flash("Floor added successfully!", "success")
            return redirect(url_for('floor'))


@app.route("/add-unit",methods=["GET","POST"])
@admin_or_owner_required()
def add_unit():
    if request.method == "GET":
        floors= Floor.query.order_by(Floor.name.asc()).all()
        return render_template('add_unit.html',floors = floors)
    elif request.method == "POST":
        name = request.form['unit_number']
        floor_id = request.form['floor_id']
        print(name+" "+floor_id)
        unit = RentalUnit(unit_number=name,floor_id=floor_id)
        db.session.add(unit)
        db.session.commit()
        flash("Unit added successfully!", "success")
        return redirect(url_for('floor'))



@app.route('/edit-floor/<int:floor_id>',methods=["GET","POST"])
@admin_or_owner_required()
def edit_floor(floor_id):
    if request.method == "GET":
        floor = Floor.query.filter_by(id=floor_id).first_or_404()
        return render_template('edit_floor.html',floor=floor)
    elif request.method == "POST":
        floor_name=request.form["floor_name"]
        print(floor_name)
        floor = Floor.query.filter_by(id=floor_id).first_or_404()

        floor.name = floor_name

        db.session.commit()
        return redirect(url_for('floor'))

@app.route('/edit-unit/<int:unit_id>',methods=["GET","POST"])
@admin_or_owner_required()
def edit_unit(unit_id):
    if request.method == "GET":
        unit = RentalUnit.query.filter_by(id=unit_id).first_or_404()
        floors = Floor.query.order_by(Floor.name.asc()).all()
        return render_template(
            "edit_unit.html",
            unit=unit,
            floors=floors
        )
        
    elif request.method == "POST":
        unit = RentalUnit.query.filter_by(id=unit_id).first_or_404()
        floors = Floor.query.order_by(Floor.name.asc()).all()
        unit.unit_number = request.form["unit_number"]
        unit.floor_id = request.form["floor_id"]
        db.session.commit()
        return redirect(url_for('floor_page',floor_id=unit.floor_id))


@app.route('/delete-floor/<int:floor_id>', methods=["POST"])
@admin_or_owner_required()
def delete_floor(floor_id):
    floor = Floor.query.filter_by(id=floor_id).first_or_404()
    db.session.delete(floor)
    db.session.commit()
    flash("floor deleted successfully!","success")
    return redirect(url_for('home'))

@app.route('/delete-unit/<int:unit_id>', methods=["POST"])
@admin_or_owner_required()
def delete_unit(unit_id):
    unit = RentalUnit.query.filter_by(id=unit_id).first_or_404()
    floor_id = unit.floor_id
    db.session.delete(unit)
    db.session.commit()
    flash("unit deleted successfully!","success")
    return redirect(url_for("floor_page", floor_id=floor_id))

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
        existing_user = User.query.filter_by(username=username).first()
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
        user.username = request.form['username']
        user.email = request.form['email']
        user.role = request.form['role']
        new_password = request.form['password']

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



@app.route('/login', methods=["GET","POST"])
def login():
    if request.method == "GET":
        return render_template('login.html')
    elif request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if not user:
            flash("The user does not exist!","error")
            return redirect(url_for("login"))

        if not bcrypt.check_password_hash(user.hashed_password, password):
            flash("Incorrect username or password!","error")
            return redirect(url_for("login"))

        session['user_id'] = user.id
        flash('Login successful!',"success")
        return redirect(url_for("home"))
        # return redirect(url_for('floor'))
        


@app.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))



