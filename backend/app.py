from flask import Flask, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_cors import CORS
from config import Config
from extensions import db, jwt
from datetime import datetime, timedelta
import calendar

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    with app.app_context():
        from models import User, Bill, MonthlyPlan, CustomCategory, Family, FamilyMember
        db.create_all()
    
    return app

app = create_app()

from routes.auth import auth_bp
from routes.bills import bills_bp
from routes.plans import plans_bp
from routes.categories import categories_bp
from routes.time import time_bp
from routes.families import families_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(bills_bp, url_prefix='/api/bills')
app.register_blueprint(plans_bp, url_prefix='/api/plans')
app.register_blueprint(categories_bp, url_prefix='/api/categories')
app.register_blueprint(time_bp, url_prefix='/api/time')
app.register_blueprint(families_bp, url_prefix='/api/families')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
