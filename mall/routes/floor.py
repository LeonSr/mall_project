from mall import app,db
from mall.models import Floor,RentalUnit
from datetime import date
from mall.decorators import admin_or_owner_required
from flask import render_template,request,flash,redirect,url_for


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

    return render_template('units.html',floor = floor, units=units,today=date.today())


@app.route("/add-floor",methods=["GET","POST"])
@admin_or_owner_required()
def add_floor():
    if request.method == "GET":
        return render_template('add_floor.html')
    elif request.method == "POST":
        floor_name = request.form["floor_name"]
        floor_name = request.form["floor_name"].strip()

        if not floor_name:
            flash("Floor name cannot be empty.", "error")
            return redirect(url_for("add_floor"))

        floor = Floor.query.filter(
            Floor.name == floor_name
        ).first()

        if floor:
            flash("Floor already exists!", "error")
            return redirect(url_for("floor"))
        else:
            new_floor = Floor(name=floor_name)
            db.session.add(new_floor)
            db.session.commit()
            flash("Floor added successfully!", "success")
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

@app.route('/delete-floor/<int:floor_id>', methods=["POST"])
@admin_or_owner_required()
def delete_floor(floor_id):
    
    floor = Floor.query.get_or_404(floor_id)
    
    has_contracts = any(
        unit.contracts
        for unit in floor.rental_units
    )

    if has_contracts:
        flash(
            "Cannot delete this floor because its units have contract history.",
            "error"
        )
        return redirect(url_for("floors"))

    try:
        db.session.delete(floor)
        db.session.commit()

        flash("Floor deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        app.logger.exception("Error deleting floor")
        flash("Something went wrong while deleting the floor.", "error")