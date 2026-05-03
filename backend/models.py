from datetime import datetime
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
import random
import string

def generate_family_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

class Family(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    family_code = db.Column(db.String(10), unique=True, nullable=False, default=generate_family_code)
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    family_fund = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    members = db.relationship('FamilyMember', backref='family', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'family_code': self.family_code,
            'creator_id': self.creator_id,
            'family_fund': self.family_fund,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class FamilyMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    family_id = db.Column(db.Integer, db.ForeignKey('family.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('family_id', 'user_id'),)

    def to_dict(self):
        return {
            'id': self.id,
            'family_id': self.family_id,
            'user_id': self.user_id,
            'joined_at': self.joined_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    bills = db.relationship('Bill', backref='user', lazy='dynamic')
    plans = db.relationship('MonthlyPlan', backref='user', lazy='dynamic')
    custom_categories = db.relationship('CustomCategory', backref='user', lazy='dynamic')
    family_memberships = db.relationship('FamilyMember', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username
        }

class CustomCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    is_expense = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'is_expense': self.is_expense
        }

class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))
    category = db.Column(db.String(50), nullable=False)
    is_expense = db.Column(db.Boolean, default=True)
    is_family_expense = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    family_id = db.Column(db.Integer, db.ForeignKey('family.id'), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'amount': self.amount,
            'description': self.description,
            'category': self.category,
            'is_expense': self.is_expense,
            'is_family_expense': self.is_family_expense,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'user_id': self.user_id,
            'family_id': self.family_id
        }

class MonthlyPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    year = db.Column(db.Integer, nullable=False)
    month = db.Column(db.Integer, nullable=False)
    budget = db.Column(db.Float, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    __table_args__ = (db.UniqueConstraint('year', 'month', 'user_id'),)

    def to_dict(self):
        return {
            'id': self.id,
            'year': self.year,
            'month': self.month,
            'budget': self.budget,
            'user_id': self.user_id
        }
