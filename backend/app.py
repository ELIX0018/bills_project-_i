from flask import Flask, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_cors import CORS
from config import Config
from extensions import db, jwt
from datetime import datetime, timedelta
import calendar

def run_migrations(app):
    with app.app_context():
        from sqlalchemy import text
        
        try:
            result = db.session.execute(text("PRAGMA table_info(bill)"))
            columns = [row[1] for row in result]
            
            if 'is_family_expense' not in columns:
                print("添加列: bill.is_family_expense")
                db.session.execute(text("ALTER TABLE bill ADD COLUMN is_family_expense BOOLEAN DEFAULT 0"))
                db.session.commit()
            
            if 'family_id' not in columns:
                print("添加列: bill.family_id")
                db.session.execute(text("ALTER TABLE bill ADD COLUMN family_id INTEGER"))
                db.session.commit()
                
        except Exception as e:
            print(f"迁移检查跳过: {e}")

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    with app.app_context():
        from models import User, Bill, MonthlyPlan, CustomCategory, Family, FamilyMember
        db.create_all()
    
    run_migrations(app)
    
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
