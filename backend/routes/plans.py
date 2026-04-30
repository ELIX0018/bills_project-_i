from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import MonthlyPlan
from extensions import db

plans_bp = Blueprint('plans', __name__)

@plans_bp.route('', methods=['GET'])
@jwt_required()
def get_plan():
    user_id = get_jwt_identity()
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    
    if not year or not month:
        return jsonify({'error': '请提供年份和月份'}), 400
    
    plan = MonthlyPlan.query.filter_by(
        user_id=user_id,
        year=year,
        month=month
    ).first()
    
    if plan:
        return jsonify(plan.to_dict()), 200
    else:
        return jsonify({'message': '本月暂无计划', 'budget': 0}), 200

@plans_bp.route('', methods=['POST'])
@jwt_required()
def set_plan():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('budget'):
        return jsonify({'error': '请提供预算金额'}), 400
    
    try:
        budget = float(data['budget'])
        if budget < 0:
            raise ValueError()
    except ValueError:
        return jsonify({'error': '请输入有效的预算金额'}), 400
    
    year = data.get('year')
    month = data.get('month')
    
    if not year or not month:
        return jsonify({'error': '请提供年份和月份'}), 400
    
    existing_plan = MonthlyPlan.query.filter_by(
        user_id=user_id,
        year=year,
        month=month
    ).first()
    
    if existing_plan:
        existing_plan.budget = budget
        db.session.commit()
        return jsonify({
            'message': '计划更新成功',
            'plan': existing_plan.to_dict()
        }), 200
    else:
        new_plan = MonthlyPlan(
            year=year,
            month=month,
            budget=budget,
            user_id=user_id
        )
        db.session.add(new_plan)
        db.session.commit()
        return jsonify({
            'message': '计划创建成功',
            'plan': new_plan.to_dict()
        }), 201

@plans_bp.route('/check-budget', methods=['GET'])
@jwt_required()
def check_budget():
    user_id = get_jwt_identity()
    from datetime import datetime
    now = datetime.now()
    year = request.args.get('year', now.year, type=int)
    month = request.args.get('month', now.month, type=int)
    
    plan = MonthlyPlan.query.filter_by(
        user_id=user_id,
        year=year,
        month=month
    ).first()
    
    if not plan or plan.budget == 0:
        return jsonify({
            'has_plan': False,
            'budget': 0,
            'current_expense': 0,
            'remaining': None,
            'exceeds_budget': False
        }), 200
    
    from models import Bill
    import calendar
    
    start_date = datetime(year, month, 1)
    _, last_day = calendar.monthrange(year, month)
    end_date = datetime(year, month, last_day, 23, 59, 59)
    
    bills = Bill.query.filter(
        Bill.user_id == user_id,
        Bill.created_at >= start_date,
        Bill.created_at <= end_date,
        Bill.is_expense == True
    ).all()
    
    current_expense = sum(bill.amount for bill in bills)
    remaining = plan.budget - current_expense
    exceeds_budget = current_expense > plan.budget
    
    return jsonify({
        'has_plan': True,
        'budget': plan.budget,
        'current_expense': current_expense,
        'remaining': remaining,
        'exceeds_budget': exceeds_budget
    }), 200
