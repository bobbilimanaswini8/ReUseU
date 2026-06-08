import os

from flask import Flask
from flask_cors import CORS
from config import Config
from db import init_db
from routes.auth import auth_bp
from routes.items import items_bp
from routes.admin import admin_bp

app = Flask(__name__)
app.config.from_object(Config)

CORS(app, supports_credentials=True, origins=["http://localhost:5500", "http://127.0.0.1:5500", "null", "file://"])

# Register blueprints
app.register_blueprint(auth_bp,  url_prefix="/api/auth")
app.register_blueprint(items_bp, url_prefix="/api/items")
app.register_blueprint(admin_bp, url_prefix="/api/admin")

@app.route("/api/health")
def health():
    return {"status": "ok", "message": "CampusSwap API is running"}
@app.route("/")
def home():
    return "CampusSwap Backend Running!"
# from flask import send_from_directory

# @app.route('/uploads/<filename>')
# def uploaded_file(filename):
#     return send_from_directory('uploads', filename)
from flask import send_from_directory
import os 
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#UPLOAD_FOLDER = "uploads" 

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory('uploads', filename)
if __name__ == "__main__":
    init_db()
    print("\n✅  CampusSwap backend running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
