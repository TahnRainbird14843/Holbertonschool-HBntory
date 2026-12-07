from flask import Flask, redirect, url_for, render_template, request, make_response
import jwt
from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os

template_dir = os.path.abspath('../templates')

app = Flask("HBntory", template_folder=template_dir)

app.config['JWT_SECRET_KEY'] = 'secret_key'

users = {
    "user": {"username": "user", "password": generate_password_hash("password"), "role": "user"},
    "admin": {"username": "admin", "password": generate_password_hash("password"), "role": "admin"}
}

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('jwt_token')

        if not token:
            return redirect(url_for('index'))

        try:
            data = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
            current_user = users[data["username"]]
        except:
            return redirect(url_for('index'))

        return f(current_user, *args, **kwargs)

    return decorated


@app.route('/')
def index():
    return render_template("login.html")


@app.route('/admin')
@token_required
def admin(current_user):
    if current_user['username'] != "admin":
        return redirect(url_for('index'))
    return ("you are logged in as an admin")


@app.route('/common-user')
@token_required
def user(current_user):
    if current_user['username'] != "user":
        return redirect(url_for('index'))
    return ("you are logged in as a common user")


@app.route('/login', methods=["POST", "GET"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and check_password_hash(users["admin"]["password"], password):
            resp = make_response(redirect(url_for("admin")))
            token = jwt.encode({'username': username, 'exp': datetime.now(timezone.utc) + timedelta(minutes=1)},
                               app.config['JWT_SECRET_KEY'], algorithm='HS256')
            resp.set_cookie('jwt_token', token)
            return resp

        elif username == "user" and check_password_hash(users["user"]["password"], password):
            resp = make_response(redirect(url_for("user")))
            token = jwt.encode({'username': username, 'exp': datetime.now(timezone.utc) + timedelta(minutes=1)},
                                app.config['JWT_SECRET_KEY'], algorithm='HS256')
            resp.set_cookie('jwt_token', token)
            return resp

    return redirect(url_for("index"))



if __name__ == "__main__":
    app.run(debug=True)


