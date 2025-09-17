from flask import Flask, render_template, request, redirect, url_for ,app
from flask_sqlalchemy import SQLAlchemy

from flask import session
import os
from dotenv import load_dotenv  # 👈 import

load_dotenv() 


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///polls.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = os.getenv("FLASK_SECRET_KEY", "defaultsecret")
db = SQLAlchemy(app)

# Poll Model
class Poll(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(200), nullable=False)
    option1 = db.Column(db.String(100), nullable=False)
    option2 = db.Column(db.String(100), nullable=False)
    votes1 = db.Column(db.Integer, default=0)
    votes2 = db.Column(db.Integer, default=0)

with app.app_context():
    db.create_all()


@app.route("/")
def index():
    polls = Poll.query.all()
    return render_template("index.html", polls=polls)

@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        question = request.form["question"]
        option1 = request.form["option1"]
        option2 = request.form["option2"]
        poll = Poll(question=question, option1=option1, option2=option2)
        db.session.add(poll)
        db.session.commit()
        return redirect(url_for("index"))
    return render_template("create.html")

@app.route("/vote/<int:poll_id>", methods=["POST"])
def vote(poll_id):
    poll = Poll.query.get_or_404(poll_id)
    choice = request.form["choice"]
    if choice == "1":
        poll.votes1 += 1
    elif choice == "2":
        poll.votes2 += 1
    db.session.commit()
    return redirect(url_for("result", poll_id=poll.id))
    

@app.route("/results/<int:poll_id>")
def result(poll_id):
    poll = Poll.query.get_or_404(poll_id)
    return render_template("result.html", poll=poll)


@app.route("/delete/<int:poll_id>", methods=["POST"])
def delete(poll_id):
    if not session.get("admin"):
        return "Unauthorized! Only admin can delete polls.", 403
    poll = Poll.query.get_or_404(poll_id)
    db.session.delete(poll)
    db.session.commit()
    return redirect(url_for("index"))



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == "admin123":  # 👈 yahan apna username/password set karo
            session["admin"] = True
            return redirect(url_for("index"))
        else:
            return "Invalid credentials!"
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("index"))




if __name__ == "__main__":
    app.run(debug=True)
