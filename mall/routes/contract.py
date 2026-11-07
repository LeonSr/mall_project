from mall import app,db
from mall.models import Floor,RentalUnit,Contract,DueRent
from datetime import date
from mall.decorators import admin_or_owner_required
from flask import render_template,request,flash,redirect,url_for
from decimal import Decimal,InvalidOperation
from datetime import datetime , date
from dateutil.relativedelta import relativedelta
from sqlalchemy import or_





@app.route('/contracts')
@admin_or_owner_required()
def contracts():
    contracts = Contract.query.order_by(Contract.id.asc()).all()
    
    return render_template('contracts.html',contracts=contracts)

@app.route('/add-contract',methods=["GET","POST"])
@admin_or_owner_required()
def add_contract():
    floors = Floor.query.order_by(Floor.name.asc()).all()
    units = RentalUnit.query.order_by(RentalUnit.unit_number.asc()).all()
    
    if request.method == "GET":
        return render_template("add_contract.html",floors=floors,units=units)
    
        
    try:
        renter_name = request.form["renter_name"].strip()
        renter_phone = request.form["renter_phone"].strip()

        floor_id = int(request.form["floor_id"])
        unit_id = int(request.form["unit_id"])
        monthly_rent = Decimal(request.form["monthly_rent"])
        months_to_rent = int(request.form["months_to_rent"])

        start_date = datetime.strptime(request.form['start_date'],"%Y-%m-%d").date()
            
        end_date = start_date + relativedelta(months=months_to_rent)
          
    except(ValueError,TypeError,KeyError,InvalidOperation):
        
        flash("Please enter valid contract information.", "error")
        return redirect(url_for("add_contract"))

    
    if not renter_name or not renter_phone:
        flash("Renter name and phone are required.", "error")
        return redirect(url_for("add_contract"))

    if  not monthly_rent.is_finite() or monthly_rent <= 0 or months_to_rent <= 0 :
        flash("rent and rental duration must be positive .", "error")
        return redirect(url_for("add_contract"))

    if end_date and end_date < start_date:
        flash("End date cannot be before start date.", "error")
        return redirect(url_for("add_contract"))

    floor = db.session.get(Floor, floor_id)
    unit = db.session.get(RentalUnit, unit_id)

    if floor is None or unit is None or unit.floor_id != floor.id:
        flash("The selected unit does not belong to that floor.", "error")
        return redirect(url_for("add_contract"))
    
    existing_contract = Contract.query.filter(
        Contract.unit_id == unit.id,
        Contract.start_date < end_date,
        or_(
            Contract.end_date.is_(None),
            Contract.end_date > start_date
        )
    ).first()
    
    if existing_contract:
        flash("This unit already has an active contract!", "error")
        return redirect(url_for("add_contract"))

    try:
        contract = Contract(
                renter_name=renter_name,
                renter_phone=renter_phone,
                unit_id=unit.id,
                start_date=start_date,
                months_to_rent=months_to_rent,
                end_date=end_date,
                monthly_rent=monthly_rent,
            
            )
        
        db.session.add(contract)
        db.session.flush()

        for month in range(1,months_to_rent+1):
            due_date = start_date+relativedelta(months=month)
            due_rent = DueRent(contract_id = contract.id,due_date=due_date,amount=monthly_rent,paid_amount=Decimal("0.00"),status='unpaid')
            db.session.add(due_rent)
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("somthing went wrong ....","error")
        return redirect(url_for("add_contract"))

    flash("Contract created successfully!", "success")
    return redirect(url_for("home"))



@app.route('/edit-contract/<int:contract_id>', methods=["GET", "POST"])
@admin_or_owner_required()
def edit_contract(contract_id):
    floors = Floor.query.order_by(Floor.name.asc()).all()
    units = RentalUnit.query.order_by(RentalUnit.unit_number.asc()).all()

    contract = Contract.query.filter_by(id=contract_id).first_or_404()

    if request.method == "GET":
        return render_template(
            "edit_contract.html",
            contract=contract,
            floors=floors,
            units=units
        )

    try:
        renter_name = request.form["renter_name"].strip()
        renter_phone = request.form["renter_phone"].strip()

        unit_id = int(request.form["unit_id"])
        floor_id = int(request.form["floor_id"])

        monthly_rent = Decimal(request.form["monthly_rent"])
        start_date = datetime.strptime(
            request.form["start_date"], "%Y-%m-%d"
        ).date()

        months_to_rent = int(request.form["months_to_rent"])

    except (ValueError, TypeError, KeyError, InvalidOperation):
        flash("Please enter valid contract information.", "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))

    if not renter_name or not renter_phone:
        flash("Renter name and phone are required.", "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))

    if (
        not monthly_rent.is_finite()
        or monthly_rent <= 0
        or months_to_rent <= 0
    ):
        flash("Rent and rental duration must be positive.", "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))

    unit = db.session.get(RentalUnit, unit_id)
    floor = db.session.get(Floor, floor_id)

    if unit is None or floor is None or unit.floor_id != floor.id:
        flash("The selected unit does not belong to that floor.", "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))

    end_date = start_date + relativedelta(months=months_to_rent)

    conflict = Contract.query.filter(
        Contract.unit_id == unit_id,
        Contract.id != contract.id,
        Contract.start_date < end_date,
        or_(
            Contract.end_date.is_(None),
            Contract.end_date > start_date
        )
    ).first()

    if conflict:
        flash("This unit already has a conflicting contract!", "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))

    try:
        due_rents = sorted(
            contract.due_rents,
            key=lambda rent: rent.due_date
        )

        if months_to_rent < len(due_rents):
            records_to_remove = due_rents[months_to_rent:]

            for rent in records_to_remove:
                if rent.payments:
                    raise ValueError(
                        "Cannot reduce contract duration because "
                        "the rent obligations being removed have payments."
                    )

        contract.renter_name = renter_name
        contract.renter_phone = renter_phone
        contract.unit_id = unit_id
        contract.monthly_rent = monthly_rent
        contract.start_date = start_date
        contract.months_to_rent = months_to_rent
        contract.end_date = end_date

        for index, due_rent in enumerate(due_rents[:months_to_rent], start=1):

            due_rent.due_date = start_date + relativedelta(months=index)
            due_rent.amount = monthly_rent

         
            if due_rent.paid_amount <= 0:
                due_rent.status = "unpaid"

            elif due_rent.paid_amount >= due_rent.amount:
                due_rent.status = "paid"

            else:
                due_rent.status = "debt"

        if months_to_rent > len(due_rents):

            for index in range(len(due_rents) + 1, months_to_rent + 1):

                due_rent = DueRent(
                    contract_id=contract.id,
                    due_date=start_date + relativedelta(months=index),
                    amount=monthly_rent,
                    paid_amount=Decimal("0.00"),
                    status="unpaid"
                )

                db.session.add(due_rent)

        if months_to_rent < len(due_rents):

            for rent in due_rents[months_to_rent:]:
                db.session.delete(rent)

        db.session.commit()

        flash("Contract and rent schedule updated successfully.", "success")
        return redirect(url_for("contracts"))

    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))

    except Exception:
        db.session.rollback()
        app.logger.exception("Error updating contract and rent schedule")
        flash("Something went wrong while updating the contract.", "error")
        return redirect(url_for("edit_contract", contract_id=contract.id))


@app.route('/delete-contract/<int:contract_id>',methods=['POST'])
@admin_or_owner_required()
def delete_contract(contract_id):
    contract = Contract.query.filter_by(id=contract_id).first_or_404()
    has_payments = any(
        due_rent.payments
        for due_rent in contract.due_rents
    )
    if has_payments:
        flash(
            "Cannot delete this contract because it has payment history.",
            "error"
        )
        return redirect(url_for("contracts"))

    try:
        db.session.delete(contract)
        db.session.commit()

        flash("Contract deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        app.logger.exception("Error deleting contract")
        flash("Something went wrong while deleting the contract.", "error")

    return redirect(url_for("contracts"))

