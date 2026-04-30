from flask import Blueprint, jsonify
from datetime import datetime

time_bp = Blueprint('time', __name__)

@time_bp.route('/sync', methods=['GET'])
def sync_time():
    now = datetime.now()
    return jsonify({
        'server_time': now.strftime('%Y-%m-%d %H:%M:%S'),
        'timestamp': now.timestamp(),
        'timezone': 'UTC+8'
    }), 200

@time_bp.route('/current', methods=['GET'])
def get_current_time():
    now = datetime.now()
    return jsonify({
        'year': now.year,
        'month': now.month,
        'day': now.day,
        'hour': now.hour,
        'minute': now.minute,
        'second': now.second,
        'formatted': now.strftime('%Y-%m-%d %H:%M:%S')
    }), 200
