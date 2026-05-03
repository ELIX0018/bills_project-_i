from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import CustomCategory, FamilyMember
from extensions import db

categories_bp = Blueprint('categories', __name__)

DEFAULT_EXPENSE_CATEGORIES = [
    {'id': 'default_exp_1', 'name': '餐饮', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_2', 'name': '交通', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_3', 'name': '购物', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_4', 'name': '娱乐', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_5', 'name': '医疗', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_6', 'name': '住房', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_7', 'name': '教育', 'is_expense': True, 'is_default': True},
    {'id': 'default_exp_8', 'name': '其他支出', 'is_expense': True, 'is_default': True}
]

DEFAULT_INCOME_CATEGORIES = [
    {'id': 'default_inc_1', 'name': '工资', 'is_expense': False, 'is_default': True},
    {'id': 'default_inc_2', 'name': '奖金', 'is_expense': False, 'is_default': True},
    {'id': 'default_inc_3', 'name': '投资', 'is_expense': False, 'is_default': True},
    {'id': 'default_inc_4', 'name': '兼职', 'is_expense': False, 'is_default': True},
    {'id': 'default_inc_5', 'name': '其他收入', 'is_expense': False, 'is_default': True}
]

FAMILY_EXPENSE_CATEGORY = {'id': 'family_expense', 'name': '家庭支出', 'is_expense': True, 'is_default': True, 'is_family': True}

@categories_bp.route('', methods=['GET'])
@jwt_required()
def get_categories():
    user_id = get_jwt_identity()
    is_expense = request.args.get('is_expense', 'true').lower() == 'true'
    
    custom_categories = CustomCategory.query.filter_by(
        user_id=user_id,
        is_expense=is_expense
    ).all()
    
    custom_list = [cat.to_dict() for cat in custom_categories]
    for cat in custom_list:
        cat['is_default'] = False
    
    default_list = DEFAULT_EXPENSE_CATEGORIES if is_expense else DEFAULT_INCOME_CATEGORIES
    
    all_categories = list(default_list) + custom_list
    
    if is_expense:
        has_family = FamilyMember.query.filter_by(user_id=user_id).first() is not None
        if has_family:
            all_categories.insert(0, FAMILY_EXPENSE_CATEGORY)
    
    return jsonify({
        'categories': all_categories,
        'is_expense': is_expense
    }), 200

@categories_bp.route('', methods=['POST'])
@jwt_required()
def add_custom_category():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': '分类名称不能为空'}), 400
    
    name = data['name'].strip()
    if not name:
        return jsonify({'error': '分类名称不能为空'}), 400
    
    is_expense = data.get('is_expense', True)
    
    existing_custom = CustomCategory.query.filter_by(
        user_id=user_id,
        name=name,
        is_expense=is_expense
    ).first()
    
    if existing_custom:
        return jsonify({'error': '该分类已存在'}), 400
    
    default_list = DEFAULT_EXPENSE_CATEGORIES if is_expense else DEFAULT_INCOME_CATEGORIES
    for default_cat in default_list:
        if default_cat['name'] == name:
            return jsonify({'error': '该分类已存在于默认分类中'}), 400
    
    new_category = CustomCategory(
        name=name,
        is_expense=is_expense,
        user_id=user_id
    )
    
    db.session.add(new_category)
    db.session.commit()
    
    return jsonify({
        'message': '自定义分类添加成功',
        'category': {**new_category.to_dict(), 'is_default': False}
    }), 201

@categories_bp.route('/<int:category_id>', methods=['DELETE'])
@jwt_required()
def delete_custom_category(category_id):
    user_id = get_jwt_identity()
    category = CustomCategory.query.filter_by(
        id=category_id,
        user_id=user_id
    ).first()
    
    if not category:
        return jsonify({'error': '分类不存在'}), 404
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify({'message': '分类删除成功'}), 200
