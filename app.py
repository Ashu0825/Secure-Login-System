from flask import Flask, render_template, request, session, redirect, url_for
import bcrypt
import sqlite3
app = Flask(__name__)
app.secret_key = "mysecretkey123"

@app.route("/")
def home():
    return "Secure Login System Working!"
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        if username == "" or email == "" or password == "":
           return "All fields are required"

        if len(password) < 8:
           return "Password must be at least 8 characters"

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        )

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (
                username,
                email,
                hashed_password.decode("utf-8")
            )
        )

        conn.commit()
        conn.close()

        return "User Registered Successfully"

    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]
        
        if username == "" or password == "":
         return "Please enter Username and Password"

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            stored_password = user[3]

            if bcrypt.checkpw(
                password.encode("utf-8"),
                stored_password.encode("utf-8")
            ):
                session["username"] = username
                return redirect(url_for("dashboard"))
            else:
                return "Invalid Password"

        else:
            return "User Not Found"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    if "username" in session:
        return render_template("dashboard.html")

    return redirect(url_for("login"))

@app.route("/logout")
def logout():

    session.pop("username", None)

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)