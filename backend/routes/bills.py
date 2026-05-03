from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Bill, MonthlyPlan, User, FamilyMember, Family
from extensions import db
from datetime import datetime, timedelta
import calendar
import csv
import io
import json

bills_bp = Blueprint('bills', __name__)

DEFAULT_EXPENSE_CATEGORIES = ['餐饮', '交通', '购物', '娱乐', '医疗', '住房', '教育', '其他支出']
DEFAULT_INCOME_CATEGORIES = ['工资', '奖金', '投资', '兼职', '其他收入']
FAMILY_EXPENSE_CATEGORY = '家庭支出'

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
    
    is_family_expense = False
    family_id = None
    updated_family_fund = None
    
    if is_expense and category == FAMILY_EXPENSE_CATEGORY:
        membership = FamilyMember.query.filter_by(user_id=user_id).first()
        if not membership:
            return jsonify({'error': '您不属于任何家庭，无法使用家庭支出分类'}), 400
        
        family = Family.query.get(membership.family_id)
        if family.family_fund < amount:
            return jsonify({'error': f'家庭基金不足，当前基金: ¥{family.family_fund:.2f}'}), 400
        
        is_family_expense = True
        family_id = family.id
        
        family.family_fund = family.family_fund - amount
        updated_family_fund = family.family_fund
    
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
        is_family_expense=is_family_expense,
        created_at=created_at if created_at else now,
        user_id=user_id,
        family_id=family_id
    )
    
    db.session.add(bill)
    db.session.commit()
    
    response_data = {
        'message': '账单添加成功',
        'bill': bill.to_dict()
    }
    
    if is_family_expense and updated_family_fund is not None:
        response_data['family_fund'] = updated_family_fund
    
    return jsonify(response_data), 201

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
    
    if bill.is_family_expense and bill.family_id:
        family = Family.query.get(bill.family_id)
        if family:
            family.family_fund = family.family_fund + bill.amount
    
    db.session.delete(bill)
    db.session.commit()
    
    return jsonify({'message': '账单删除成功'}), 200

ALIPAY_CATEGORY_MAP = {
    '餐饮美食': '餐饮',
    '日用百货': '购物',
    '交通出行': '交通',
    '充值缴费': '住房',
    '家居家装': '住房',
    '数码电器': '购物',
    '服饰装扮': '购物',
    '运动户外': '娱乐',
    '休闲娱乐': '娱乐',
    '美容护肤': '购物',
    '教育培训': '教育',
    '医疗健康': '医疗',
    '生活服务': '其他支出',
    '收入': '其他收入',
    '转账': '其他收入',
    '退款': '其他收入',
}

def map_alipay_category(category_name, is_expense):
    if not category_name:
        return '其他支出' if is_expense else '其他收入'
    
    category_name = category_name.strip()
    if category_name in ALIPAY_CATEGORY_MAP:
        mapped = ALIPAY_CATEGORY_MAP[category_name]
        if is_expense and mapped in DEFAULT_EXPENSE_CATEGORIES:
            return mapped
        if not is_expense and mapped in DEFAULT_INCOME_CATEGORIES:
            return mapped
    
    return '其他支出' if is_expense else '其他收入'

def parse_alipay_amount(amount_str):
    if not amount_str:
        return 0.0
    amount_str = amount_str.strip().replace('¥', '').replace(' ', '')
    try:
        return abs(float(amount_str))
    except ValueError:
        return 0.0

def parse_alipay_datetime(date_str):
    if not date_str:
        return datetime.now()
    date_str = date_str.strip()
    try:
        return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
    except ValueError:
        try:
            return datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            return datetime.now()

@bills_bp.route('/import/alipay', methods=['POST'])
@jwt_required()
def import_alipay():
    user_id = get_jwt_identity()
    
    if 'file' not in request.files:
        return jsonify({'error': '请选择要导入的文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '请选择要导入的文件'}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({'error': '请上传CSV格式的文件'}), 400
    
    try:
        raw_content = file.read()
        
        file_content = None
        encodings_to_try = ['utf-8-sig', 'utf-8', 'gbk', 'gb2312', 'gb18030', 'big5']
        
        for encoding in encodings_to_try:
            try:
                file_content = raw_content.decode(encoding)
                break
            except (UnicodeDecodeError, LookupError):
                continue
        
        if file_content is None:
            return jsonify({'error': '无法识别文件编码，请确保是支付宝导出的CSV文件'}), 400
        
        csv_file = io.StringIO(file_content)
        reader = csv.reader(csv_file)
        
        rows = list(reader)
        
        header_row_index = -1
        for i, row in enumerate(rows):
            if len(row) >= 2 and ('时间' in row[0] or '交易时间' in row[0] or '日期' in row[0]):
                header_row_index = i
                break
        
        if header_row_index == -1:
            return jsonify({'error': '无法识别CSV格式，请确保是支付宝导出的账单文件'}), 400
        
        header = rows[header_row_index]
        data_rows = rows[header_row_index + 1:]
        
        time_col = -1
        type_col = -1
        category_col = -1
        amount_col = -1
        desc_col = -1
        merchant_col = -1
        status_col = -1
        
        for i, col in enumerate(header):
            col_lower = col.lower()
            if '时间' in col or '交易时间' in col or '日期' in col:
                time_col = i
            elif '类型' in col or '收支类型' in col:
                type_col = i
            elif '分类' in col or '收支类别' in col:
                category_col = i
            elif '金额' in col or '收支金额' in col:
                amount_col = i
            elif '商品' in col or '商品名称' in col or '备注' in col:
                desc_col = i
            elif '商户' in col or '交易对方' in col:
                merchant_col = i
            elif '状态' in col or '交易状态' in col:
                status_col = i
        
        imported_count = 0
        skipped_count = 0
        bills = []
        
        for row in data_rows:
            if not row or len(row) < 2:
                continue
            
            if status_col >= 0 and status_col < len(row):
                status = row[status_col].strip() if row[status_col] else ''
                if status in ['交易关闭', '关闭', '退款']:
                    skipped_count += 1
                    continue
            
            is_expense = True
            if type_col >= 0 and type_col < len(row):
                type_val = row[type_col].strip() if row[type_col] else ''
                if '收入' in type_val or '退款' in type_val:
                    is_expense = False
            
            if amount_col >= 0 and amount_col < len(row):
                amount = parse_alipay_amount(row[amount_col])
                if amount <= 0:
                    skipped_count += 1
                    continue
            else:
                skipped_count += 1
                continue
            
            created_at = datetime.now()
            if time_col >= 0 and time_col < len(row):
                created_at = parse_alipay_datetime(row[time_col])
            
            category = '其他支出' if is_expense else '其他收入'
            if category_col >= 0 and category_col < len(row):
                category = map_alipay_category(row[category_col], is_expense)
            
            description = ''
            if desc_col >= 0 and desc_col < len(row):
                description = row[desc_col].strip() if row[desc_col] else ''
            if merchant_col >= 0 and merchant_col < len(row):
                merchant = row[merchant_col].strip() if row[merchant_col] else ''
                if merchant:
                    if description:
                        description = f"{description} - {merchant}"
                    else:
                        description = merchant
            
            existing_bill = Bill.query.filter_by(
                user_id=user_id,
                amount=amount,
                category=category,
                is_expense=is_expense,
                created_at=created_at
            ).first()
            
            if existing_bill:
                skipped_count += 1
                continue
            
            bill = Bill(
                amount=amount,
                description=description,
                category=category,
                is_expense=is_expense,
                created_at=created_at,
                user_id=user_id
            )
            
            db.session.add(bill)
            bills.append(bill)
            imported_count += 1
        
        db.session.commit()
        
        return jsonify({
            'message': f'导入成功',
            'imported_count': imported_count,
            'skipped_count': skipped_count,
            'bills': [bill.to_dict() for bill in bills]
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'导入失败: {str(e)}'}), 500

@bills_bp.route('/export', methods=['GET'])
@jwt_required()
def export_bills():
    user_id = get_jwt_identity()
    
    bills = Bill.query.filter_by(user_id=user_id).order_by(Bill.created_at.desc()).all()
    
    export_data = {
        'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'version': '1.0',
        'bills': []
    }
    
    for bill in bills:
        export_data['bills'].append({
            'amount': bill.amount,
            'description': bill.description,
            'category': bill.category,
            'is_expense': bill.is_expense,
            'created_at': bill.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    return jsonify(export_data), 200

@bills_bp.route('/import', methods=['POST'])
@jwt_required()
def import_bills():
    user_id = get_jwt_identity()
    
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '请选择要导入的文件'}), 400
        
        try:
            file_content = file.read().decode('utf-8')
            data = json.loads(file_content)
        except Exception as e:
            return jsonify({'error': f'文件解析失败: {str(e)}'}), 400
    else:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请提供要导入的数据'}), 400
    
    if 'bills' not in data or not isinstance(data['bills'], list):
        return jsonify({'error': '无效的数据格式，缺少 bills 数组'}), 400
    
    imported_count = 0
    skipped_count = 0
    bills = []
    
    for item in data['bills']:
        if not isinstance(item, dict):
            skipped_count += 1
            continue
        
        amount = item.get('amount')
        if amount is None:
            skipped_count += 1
            continue
        
        try:
            amount = float(amount)
            if amount <= 0:
                skipped_count += 1
                continue
        except (ValueError, TypeError):
            skipped_count += 1
            continue
        
        is_expense = item.get('is_expense', True)
        if not isinstance(is_expense, bool):
            is_expense = True
        
        category = item.get('category', '其他支出' if is_expense else '其他收入')
        if not category:
            category = '其他支出' if is_expense else '其他收入'
        
        description = item.get('description', '')
        if description is None:
            description = ''
        
        created_at = datetime.now()
        created_at_str = item.get('created_at')
        if created_at_str:
            try:
                created_at = datetime.strptime(created_at_str, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                try:
                    created_at = datetime.strptime(created_at_str, '%Y-%m-%d')
                except ValueError:
                    pass
        
        existing_bill = Bill.query.filter_by(
            user_id=user_id,
            amount=amount,
            category=category,
            is_expense=is_expense,
            created_at=created_at
        ).first()
        
        if existing_bill:
            skipped_count += 1
            continue
        
        bill = Bill(
            amount=amount,
            description=str(description),
            category=str(category),
            is_expense=is_expense,
            created_at=created_at,
            user_id=user_id
        )
        
        db.session.add(bill)
        bills.append(bill)
        imported_count += 1
    
    db.session.commit()
    
    return jsonify({
        'message': f'导入成功',
        'imported_count': imported_count,
        'skipped_count': skipped_count,
        'bills': [bill.to_dict() for bill in bills]
    }), 200
