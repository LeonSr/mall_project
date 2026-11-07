
from mall import app,db
from functools import wraps
from flask import session, redirect, url_for, flash
from mall.models import User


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
