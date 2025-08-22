from flask import Flask, jsonify
from routes.users import users_bp
from routes.projects import projects_bp
from routes.bugs import bugs_bp
from flask import  render_template, request, jsonify, redirect, url_for, session

from services.db import get_db

app = Flask(__name__)

# Register routes
app.register_blueprint(users_bp)
app.register_blueprint(projects_bp)
app.register_blueprint(bugs_bp)

@app.route("/")
# def home():
#     return jsonify({"message": "Bug Finder API is running!"})

def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
