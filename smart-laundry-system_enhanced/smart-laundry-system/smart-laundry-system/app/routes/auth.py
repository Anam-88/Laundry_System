from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from app.singleton.database_manager import db
from app.models.user import User
from app.routes.extension import Registration


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        cellno= request.form["cellno"]
        address= request.form["address"]

        if User.query.filter_by(email=email).first():
            flash("Email already registered", "error")
            return redirect(url_for("auth.register"))
        user = User(name=name, email=email, cellno=cellno, address=address)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        Registration(user.email)

        return redirect(url_for("main.dashboard"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            if(user.is_admin):
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("main.dashboard"))

        flash("Invalid credentials", "error")
    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.landing"))
