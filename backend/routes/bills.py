from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Bill, MonthlyPlan, User
from extensions import db
from datetime import datetime
import calendar

bills_bp = Blueprint('bills', __name__)

DEFAULT_EXPENSE_CATEGORIES = ['餐饮', '交通', '购物', '娱乐', '医疗', '住房', '教育', '其他支出']
DEFAULT_INCOME_CATEGORIES = ['工资', '奖金', '投资', '兼职', '其他收入']

@bills_bp.route('', methods=['GET'])
@jwt_required()
def get_bills():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Bill.query.filter_by(user_id=user_id).order_by(Bill.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    bills = [bill.to_dict() for bill in pagination.items]
    
    return jsonify({
        'bills': bills,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@bills_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_monthly_stats():
    user_id = get_jwt_identity()
    now = datetime.now()
    year = request.args.get('year', now.year, type=int)
    month = request.args.get('month', now.month, type=int)
    
    start_date = datetime(year, month, 1)
    _, last_day = calendar.monthrange(year, month)
    end_date = datetime(year, month, last_day, 23, 59, 59)
    
    bills = Bill.query.filter(
        Bill.user_id == user_id,
        Bill.created_at >= start_date,
        Bill.created_at <= end_date
    ).all()
    
    total_expense = sum(bill.amount for bill in bills if bill.is_expense)
    total_income = sum(bill.amount for bill in bills if not bill.is_expense)
    
    plan = MonthlyPlan.query.filter_by(
        user_id=user_id,
        year=year,
        month=month
    ).first()
    
    budget = plan.budget if plan else 0
    remaining = budget - total_expense if budget > 0 else None
    exceeds_budget = budget > 0 and total_expense > budget
    
    category_stats = {}
    for bill in bills:
        category = bill.category
        if category not in category_stats:
            category_stats[category] = {'expense': 0, 'income': 0}
        
        if bill.is_expense:
            category_stats[category]['expense'] += bill.amount
        else:
            category_stats[category]['income'] += bill.amount
    
    return jsonify({
        'year': year,
        'month': month,
        'total_expense': total_expense,
        'total_income': total_income,
        'budget': budget,
        'remaining': remaining,
        'exceeds_budget': exceeds_budget,
        'category_stats': category_stats
    }), 200

@bills_bp.route('', methods=['POST'])
@jwt_required()
def add_bill():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('amount'):
        return jsonify({'error': '金额不能为空'}), 400
    
    try:
        amount = float(data['amount'])
        if amount <= 0:
            raise ValueError()
    except ValueError:
        return jsonify({'error': '请输入有效的金额'}), 400
    
    is_expense = data.get('is_expense', True)
    category = data.get('category', '其他支出' if is_expense else '其他收入')
    
    now = datetime.now()
    created_at = None
    if data.get('created_at'):
        try:
            created_at = datetime.strptime(data['created_at'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            pass
    
    bill = Bill(
        amount=amount,
        description=data.get('description', ''),
        category=category,
        is_expense=is_expense,
        created_at=created_at if created_at else now,
        user_id=user_id
    )
    
    db.session.add(bill)
    db.session.commit()
    
    return jsonify({
        'message': '账单添加成功',
        'bill': bill.to_dict()
    }), 201

@bills_bp.route('/<int:bill_id>', methods=['DELETE'])
@jwt_required()
def delete_bill(bill_id):
    user_id = get_jwt_identity()
    bill = Bill.query.filter_by(id=bill_id, user_id=user_id).first()
    
    if not bill:
        return jsonify({'error': '账单不存在'}), 404
    
    db.session.delete(bill)
    db.session.commit()
    
    return jsonify({'message': '账单删除成功'}), 200
