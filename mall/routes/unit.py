from mall import app,db
from mall.models import Floor,RentalUnit
from datetime import date
from mall.decorators import admin_or_owner_required
from flask import render_template,request,flash,redirect,url_for





@app.route("/add-unit",methods=["GET","POST"])
@admin_or_owner_required()
def add_unit():
    if request.method == "GET":
        floors= Floor.query.order_by(Floor.name.asc()).all()
        return render_template('add_unit.html',floors = floors)
    elif request.method == "POST":
        try:
            floor_id = int(request.form["floor_id"])
        except (ValueError, TypeError, KeyError):
            flash("Please select a valid floor.", "error")
            return redirect(url_for("add_unit"))

        floor = db.session.get(Floor, floor_id)

        if floor is None:
            flash("The selected floor does not exist.", "error")
            return redirect(url_for("add_unit"))
        name = request.form['unit_number']
        unit = RentalUnit(unit_number=name,floor_id=floor_id)
        db.session.add(unit)
        db.session.commit()
        flash("Unit added successfully!", "success")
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
        try:
            floor_id = int(request.form["floor_id"])
        except (ValueError, TypeError, KeyError):
            flash("Please select a valid floor.", "error")
            return redirect(url_for("edit_unit", unit_id=unit.id))

        floor = db.session.get(Floor, floor_id)

        if floor is None:
            flash("The selected floor does not exist.", "error")
            return redirect(url_for("edit_unit", unit_id=unit.id))

        unit.floor_id = floor.id
        db.session.commit()
        return redirect(url_for('floor_page',floor_id=unit.floor_id))




    return redirect(url_for("floors"))

@app.route('/delete-unit/<int:unit_id>', methods=["POST"])
@admin_or_owner_required()
def delete_unit(unit_id):
   
    unit = RentalUnit.query.get_or_404(unit_id)
    floor_id = unit.floor_id
    if unit.contracts:
        flash(
            "Cannot delete this unit because it has contract history.",
            "error"
        )
        return redirect(url_for("floor_page", floor_id=floor_id))

    try:
        db.session.delete(unit)
        db.session.commit()

        flash("Unit deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        app.logger.exception("Error deleting unit")
        flash("Something went wrong while deleting the unit.", "error")

    return redirect(url_for("floor_page", floor_id=floor_id))
