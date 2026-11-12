from mall import app,db,bcrypt
from mall.models import DueRent,Payment
from datetime import date,datetime
from mall.decorators import admin_or_owner_required,owner_required
from flask import render_template,request,flash,redirect,url_for
from sqlalchemy import or_
from decimal import Decimal,InvalidOperation



@app.route('/rents/<int:contract_id>')
@admin_or_owner_required()
def rents(contract_id):
    rents= DueRent.query.filter_by(contract_id=contract_id).all()
    return render_template('rents.html' ,rents = rents)


@app.route('/payment/<int:duerent_id>',methods=['GET','POST'])
@admin_or_owner_required()
def payment(duerent_id):
    duerent = DueRent.query.filter_by(id=duerent_id).first_or_404()
    if request.method == 'GET':
        return render_template("add_payment.html",duerent = duerent)
    elif request.method == 'POST':
        payment_date = datetime.strptime(request.form["payment_date"],"%Y-%m-%d").date()
        amount = Decimal(request.form['amount'])
        discription = request.form['discription'].strip()


        left_to_pay = duerent.amount - duerent.paid_amount

        if not amount.is_finite() or amount <= 0:
            flash("Enter a valid positive amount.", "error")
            return redirect(url_for('payment', duerent_id=duerent.id))

        

        if amount > duerent.amount:
            flash("Payment exceeds the remaining balance!", "error")
            return redirect(url_for('payment', duerent_id=duerent.id))
        
        
        try:
            payment = Payment(due_rent_id=duerent.id,payment_date=payment_date,amount=amount,discription=discription)
            db.session.add(payment)
            db.session.flush()
            left_amount = duerent.amount - amount
            paid_amount = duerent.paid_amount + amount
            duerent.amount = left_amount
            duerent.paid_amount = paid_amount
            
            if duerent.amount == 0:
                duerent.status = "paid"
            db.session.commit()
            flash("the payment has been successful.","success")

        except Exception as e:
            print(e)
            db.session.rollback()
            flash("somthing went wrong ....","error")
            return redirect(url_for('payment',duerent_id = duerent.id))




        
        return redirect( url_for('rents',contract_id = duerent.contract_id))


@app.route('/payment-list')
@admin_or_owner_required()
def payment_list():
    payments = Payment.query.order_by(Payment.id.asc()).all()
    return render_template('payment_list.html',payments = payments)



@app.route('/edit-payment/<int:payment_id>', methods=['GET', 'POST'])
@admin_or_owner_required()
def edit_payment(payment_id):

    payment = Payment.query.filter_by(id=payment_id).first_or_404()
    duerent = payment.due_rent

    if request.method == 'GET':
        return render_template(
            'edit_payment.html',
            payment=payment
        )

    try:
        payment_date = datetime.strptime(
            request.form['payment_date'], '%Y-%m-%d'
        ).date()

        amount = Decimal(request.form['amount'])
        discription = request.form['discription'].strip()

        if not amount.is_finite() or amount <= 0:
            flash("Enter a valid positive amount.", "error")
            return redirect(url_for('edit_payment', payment_id=payment.id))

        # Restore the old payment amount temporarily.
        available_amount = duerent.amount + payment.amount

        if amount > available_amount:
            flash("Payment exceeds the remaining rent balance!", "error")
            return redirect(url_for('edit_payment', payment_id=payment.id))

        # Update DueRent balances.
        duerent.amount = available_amount - amount
        duerent.paid_amount = duerent.paid_amount - payment.amount + amount

        # Update payment information.
        payment.payment_date = payment_date
        payment.amount = amount
        payment.discription = discription

        # Update rent status.
        if duerent.amount == 0:
            duerent.status = "paid"
        elif duerent.paid_amount == 0:
            duerent.status = "unpaid"
        else:
            duerent.status = "partial"

        db.session.commit()

        flash("Payment updated successfully!", "success")

        return redirect(url_for('payment_list'))

    except (ValueError, InvalidOperation):
        db.session.rollback()
        flash("Invalid payment date or amount.", "error")
        return redirect(url_for('edit_payment', payment_id=payment.id))

    except Exception as e:
        print(e)
        db.session.rollback()
        flash("Something went wrong.", "error")
        return redirect(url_for('edit_payment', payment_id=payment.id))



@app.route('/delete-payment/<int:payment_id>', methods=['POST'])
@admin_or_owner_required()
def delete_payment(payment_id):

    payment = Payment.query.filter_by(id=payment_id).first_or_404()

    duerent = payment.due_rent

    try:
        duerent.amount += payment.amount

        duerent.paid_amount -= payment.amount

        if duerent.paid_amount == 0:
            duerent.status = "unpaid"
        else:
            duerent.status = "partial"

        db.session.delete(payment)

        db.session.commit()

        flash("Payment deleted successfully!", "success")

    except Exception as e:
        print(e)
        db.session.rollback()
        flash("Something went wrong while deleting payment.", "error")

    return redirect(url_for('payment_list'))