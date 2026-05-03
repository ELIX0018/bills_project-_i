from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Family, FamilyMember, Bill, User
from extensions import db
from datetime import datetime
import calendar

families_bp = Blueprint('families', __name__)

@families_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_family():
    user_id = get_jwt_identity()
    
    membership = FamilyMember.query.filter_by(user_id=user_id).first()
    
    if not membership:
        return jsonify({'family': None, 'is_creator': False}), 200
    
    family = Family.query.get(membership.family_id)
    is_creator = family.creator_id == user_id
    
    members = FamilyMember.query.filter_by(family_id=family.id).all()
    member_ids = [m.user_id for m in members]
    users = User.query.filter(User.id.in_(member_ids)).all()
    user_map = {u.id: u.username for u in users}
    
    members_with_info = []
    for m in members:
        members_with_info.append({
            'id': m.id,
            'user_id': m.user_id,
            'username': user_map.get(m.user_id, '未知用户'),
            'joined_at': m.joined_at.strftime('%Y-%m-%d %H:%M:%S'),
            'is_creator': m.user_id == family.creator_id
        })
    
    return jsonify({
        'family': family.to_dict(),
        'is_creator': is_creator,
        'members': members_with_info
    }), 200

@families_bp.route('', methods=['POST'])
@jwt_required()
def create_family():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    existing_membership = FamilyMember.query.filter_by(user_id=user_id).first()
    if existing_membership:
        return jsonify({'error': '您已属于一个家庭，请先退出当前家庭'}), 400
    
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'error': '家庭名称不能为空'}), 400
    
    family_fund = data.get('family_fund', 0.0)
    try:
        family_fund = float(family_fund)
        if family_fund < 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({'error': '请输入有效的家庭基金金额'}), 400
    
    from models import generate_family_code
    family_code = generate_family_code()
    while Family.query.filter_by(family_code=family_code).first():
        family_code = generate_family_code()
    
    family = Family(
        name=name,
        family_code=family_code,
        creator_id=user_id,
        family_fund=family_fund
    )
    
    db.session.add(family)
    db.session.flush()
    
    membership = FamilyMember(
        family_id=family.id,
        user_id=user_id
    )
    db.session.add(membership)
    
    db.session.commit()
    
    return jsonify({
        'message': '家庭创建成功',
        'family': family.to_dict()
    }), 201

@families_bp.route('/join', methods=['POST'])
@jwt_required()
def join_family():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    existing_membership = FamilyMember.query.filter_by(user_id=user_id).first()
    if existing_membership:
        return jsonify({'error': '您已属于一个家庭，请先退出当前家庭'}), 400
    
    family_code = data.get('family_code', '').strip().upper()
    if not family_code:
        return jsonify({'error': '请输入家庭码'}), 400
    
    family = Family.query.filter_by(family_code=family_code).first()
    if not family:
        return jsonify({'error': '家庭码无效，请检查后重试'}), 404
    
    membership = FamilyMember(
        family_id=family.id,
        user_id=user_id
    )
    
    try:
        db.session.add(membership)
        db.session.commit()
    except:
        db.session.rollback()
        return jsonify({'error': '加入家庭失败'}), 500
    
    return jsonify({
        'message': '成功加入家庭',
        'family': family.to_dict()
    }), 200

@families_bp.route('/leave', methods=['POST'])
@jwt_required()
def leave_family():
    user_id = get_jwt_identity()
    
    membership = FamilyMember.query.filter_by(user_id=user_id).first()
    if not membership:
        return jsonify({'error': '您不属于任何家庭'}), 400
    
    family = Family.query.get(membership.family_id)
    
    if family.creator_id == user_id:
        other_members = FamilyMember.query.filter(
            FamilyMember.family_id == family.id,
            FamilyMember.user_id != user_id
        ).first()
        if other_members:
            return jsonify({'error': '您是家庭创建者，请先让其他成员退出家庭'}), 400
    
    db.session.delete(membership)
    
    if family.creator_id == user_id:
        db.session.delete(family)
    
    db.session.commit()
    
    return jsonify({'message': '已退出家庭'}), 200

@families_bp.route('/fund', methods=['PUT'])
@jwt_required()
def update_family_fund():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    membership = FamilyMember.query.filter_by(user_id=user_id).first()
    if not membership:
        return jsonify({'error': '您不属于任何家庭'}), 400
    
    family = Family.query.get(membership.family_id)
    
    if family.creator_id != user_id:
        return jsonify({'error': '只有家庭创建者可以修改家庭基金'}), 403
    
    new_fund = data.get('family_fund')
    if new_fund is None:
        return jsonify({'error': '请输入家庭基金金额'}), 400
    
    try:
        new_fund = float(new_fund)
        if new_fund < 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({'error': '请输入有效的家庭基金金额'}), 400
    
    family.family_fund = new_fund
    db.session.commit()
    
    return jsonify({
        'message': '家庭基金已更新',
        'family_fund': family.family_fund
    }), 200

@families_bp.route('/bills', methods=['GET'])
@jwt_required()
def get_family_bills():
    user_id = get_jwt_identity()
    
    membership = FamilyMember.query.filter_by(user_id=user_id).first()
    if not membership:
        return jsonify({'error': '您不属于任何家庭'}), 400
    
    family_id = membership.family_id
    
    members = FamilyMember.query.filter_by(family_id=family_id).all()
    member_ids = [m.user_id for m in members]
    
    users = User.query.filter(User.id.in_(member_ids)).all()
    user_map = {u.id: u.username for u in users}
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    pagination = Bill.query.filter(
        Bill.user_id.in_(member_ids)
    ).order_by(Bill.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    bills_with_username = []
    for bill in pagination.items:
        bill_dict = bill.to_dict()
        bill_dict['username'] = user_map.get(bill.user_id, '未知用户')
        bills_with_username.append(bill_dict)
    
    return jsonify({
        'bills': bills_with_username,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@families_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_family_stats():
    user_id = get_jwt_identity()
    
    membership = FamilyMember.query.filter_by(user_id=user_id).first()
    if not membership:
        return jsonify({'error': '您不属于任何家庭'}), 400
    
    family_id = membership.family_id
    family = Family.query.get(family_id)
    
    members = FamilyMember.query.filter_by(family_id=family_id).all()
    member_ids = [m.user_id for m in members]
    
    users = User.query.filter(User.id.in_(member_ids)).all()
    user_map = {u.id: u.username for u in users}
    
    now = datetime.now()
    year = request.args.get('year', now.year, type=int)
    month = request.args.get('month', now.month, type=int)
    
    start_date = datetime(year, month, 1)
    _, last_day = calendar.monthrange(year, month)
    end_date = datetime(year, month, last_day, 23, 59, 59)
    
    bills = Bill.query.filter(
        Bill.user_id.in_(member_ids),
        Bill.created_at >= start_date,
        Bill.created_at <= end_date
    ).all()
    
    user_stats = {}
    total_net_expense = 0.0
    
    for uid in member_ids:
        user_stats[uid] = {
            'user_id': uid,
            'username': user_map.get(uid, '未知用户'),
            'total_income': 0.0,
            'total_expense': 0.0,
            'family_expense': 0.0,
            'net_expense': 0.0
        }
    
    for bill in bills:
        uid = bill.user_id
        if uid in user_stats:
            if bill.is_expense:
                user_stats[uid]['total_expense'] += bill.amount
                if bill.is_family_expense:
                    user_stats[uid]['family_expense'] += bill.amount
            else:
                user_stats[uid]['total_income'] += bill.amount
    
    for uid in user_stats:
        net = user_stats[uid]['total_expense'] - user_stats[uid]['total_income']
        user_stats[uid]['net_expense'] = net
        if net > 0:
            total_net_expense += net
    
    stats_list = []
    for uid in user_stats:
        stat = user_stats[uid]
        percentage = 0.0
        if total_net_expense > 0 and stat['net_expense'] > 0:
            percentage = (stat['net_expense'] / total_net_expense) * 100
        
        stats_list.append({
            'user_id': stat['user_id'],
            'username': stat['username'],
            'total_income': round(stat['total_income'], 2),
            'total_expense': round(stat['total_expense'], 2),
            'family_expense': round(stat['family_expense'], 2),
            'net_expense': round(stat['net_expense'], 2),
            'percentage': round(percentage, 2)
        })
    
    stats_list.sort(key=lambda x: x['net_expense'], reverse=True)
    
    total_income = sum(s['total_income'] for s in stats_list)
    total_expense = sum(s['total_expense'] for s in stats_list)
    total_family_expense = sum(s['family_expense'] for s in stats_list)
    
    return jsonify({
        'year': year,
        'month': month,
        'family_fund': family.family_fund,
        'total_income': round(total_income, 2),
        'total_expense': round(total_expense, 2),
        'total_family_expense': round(total_family_expense, 2),
        'total_net_expense': round(total_net_expense, 2),
        'member_stats': stats_list
    }), 200
