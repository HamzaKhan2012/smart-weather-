from datetime import datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import UserMixin, current_user, login_required, login_user, logout_user
from flask_wtf import FlaskForm
from sqlalchemy import text
from werkzeug.security import check_password_hash
from wtforms import PasswordField, StringField
from wtforms.validators import DataRequired, Length

from app_login import login_manager
from db import engine


bp = Blueprint("auth", __name__)


class User(UserMixin):
    def __init__(self, row):
        self.id = str(row["id"])
        self.username = row["username"]
        self.role = row["role"]


@login_manager.user_loader
def load_user(uid):
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT id, username, role FROM users WHERE id=:id AND is_active=TRUE"),
            {"id": uid},
        ).mappings().first()
    return User(row) if row else None


class LoginForm(FlaskForm):
    username = StringField(validators=[DataRequired(), Length(max=60)])
    password = PasswordField(validators=[DataRequired(), Length(max=200)])


@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        with engine.begin() as connection:
            user = connection.execute(
                text("SELECT * FROM users WHERE username=:username AND is_active=TRUE"),
                {"username": form.username.data},
            ).mappings().first()
            locked = user and user["locked_until"] and user["locked_until"] > datetime.utcnow()
            if user and not locked and check_password_hash(user["password_hash"], form.password.data):
                connection.execute(
                    text("UPDATE users SET failed_logins=0, locked_until=NULL WHERE id=:id"),
                    {"id": user["id"]},
                )
                login_user(User(user))
                return redirect(url_for("dashboard.index"))
            if user:
                failures = user["failed_logins"] + 1
                until = datetime.utcnow() + timedelta(minutes=15) if failures >= 5 else None
                connection.execute(
                    text("UPDATE users SET failed_logins=:failures, locked_until=:until WHERE id=:id"),
                    {"failures": 0 if until else failures, "until": until, "id": user["id"]},
                )
        flash("Invalid credentials or account temporarily locked.")
    return render_template("login.html", form=form)


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("dashboard.index"))


def admin_required(function):
    from functools import wraps

    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != "admin":
            return ("Forbidden", 403)
        return function(*args, **kwargs)

    return wrapper
