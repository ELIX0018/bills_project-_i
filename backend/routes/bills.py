from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Bill, MonthlyPlan, User
from extensions import db
from datetime import datetime, timedelta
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

@bills_bp.route('/daily-stats', methods=['GET'])
@jwt_required()
def get_daily_stats():
    user_id = get_jwt_identity()
    now = datetime.now()
    
    period = request.args.get('period', 'week')
    year = request.args.get('year', now.year, type=int)
    month = request.args.get('month', now.month, type=int)
    
    if period == 'week':
        start_date = now - timedelta(days=6)
        start_date = datetime(start_date.year, start_date.month, start_date.day)
        end_date = datetime(now.year, now.month, now.day, 23, 59, 59)
        days_count = 7
    else:
        start_date = datetime(year, month, 1)
        _, last_day = calendar.monthrange(year, month)
        end_date = datetime(year, month, last_day, 23, 59, 59)
        days_count = last_day
    
    bills = Bill.query.filter(
        Bill.user_id == user_id,
        Bill.created_at >= start_date,
        Bill.created_at <= end_date
    ).all()
    
    daily_data = {}
    current_date = start_date
    for i in range(days_count):
        date_key = current_date.strftime('%Y-%m-%d')
        daily_data[date_key] = {'expense': 0, 'income': 0}
        current_date += timedelta(days=1)
    
    for bill in bills:
        date_key = bill.created_at.strftime('%Y-%m-%d')
        if date_key in daily_data:
            if bill.is_expense:
                daily_data[date_key]['expense'] += bill.amount
            else:
                daily_data[date_key]['income'] += bill.amount
    
    sorted_dates = sorted(daily_data.keys())
    result = []
    for date in sorted_dates:
        d = datetime.strptime(date, '%Y-%m-%d')
        if period == 'week':
            label = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][d.weekday()]
        else:
            label = str(d.day)
        result.append({
            'date': date,
            'label': label,
            'expense': round(daily_data[date]['expense'], 2),
            'income': round(daily_data[date]['income'], 2)
        })
    
    return jsonify({
        'period': period,
        'year': year,
        'month': month,
        'data': result
    }), 200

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
