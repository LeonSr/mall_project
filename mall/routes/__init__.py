from mall import app,db,bcrypt
from flask import render_template,request,redirect,url_for,flash,session,jsonify
from mall.models import Floor,RentalUnit,User,Contract,DueRent,Contract





from . import floor
from . import unit
from . import user
from . import contract
from . import payment



def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    return db.session.get(User, user_id)

@app.context_processor
def inject_user():
    return dict(current_user = get_current_user())



@app.route("/")
def home():

    floors= Floor.query.order_by(Floor.name.asc()).all()
    units = RentalUnit.query.order_by(RentalUnit.unit_number.asc()).all()
    
    current_user = get_current_user()
    print(current_user.username if current_user else "Nobody is logged in")

    return render_template('index.html',floors = floors,units=units)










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



