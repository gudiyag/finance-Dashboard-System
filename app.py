from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql
from config import Config
from auth import generate_token, admin_required, analyst_or_admin_required, viewer_or_higher_required
from services.user_service import UserService
from services.financial_service import FinancialService
from services.dashboard_service import DashboardService
from database import db_manager
import hashlib

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

user_service = UserService()
financial_service = FinancialService()
dashboard_service = DashboardService()
conn=mysql.connector.connect(host='localhost', user='Root', password='PYsw@123#Gg', database='finance')

# Initialize database tables
def init_db():
    with db_manager.get_mysql_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(36) PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                role ENUM('viewer', 'analyst', 'admin') NOT NULL DEFAULT 'viewer',
                status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',
                password_hash VARCHAR(255) NOT NULL,
                created_at DATETIME NOT NULL
            )
        """)
        conn.commit()

# @app.before_first_request
@app.before_request
def initialize():
    init_db()

# Auth Routes
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # Simple password hash (in production use bcrypt)
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    user = user_service.get_user_by_username(username)  # Add this method to UserService
    if user and user.password_hash == password_hash:
        token = generate_token(user.id, user.role)
        return jsonify({'token': token, 'user': {'id': user.id, 'role': user.role}})
    return jsonify({'error': 'Invalid credentials'}), 401

# User Management (Admin only)
@app.route('/api/users', methods=['GET'])
@admin_required
def list_users():
    users = user_service.list_users()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'role': u.role,
        'status': u.status
    } for u in users])

@app.route('/api/users', methods=['POST'])
@admin_required
def create_user():
    data = request.get_json()
    if not all(k in data for k in ['username', 'email', 'password']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    password_hash = hashlib.sha256(data['password'].encode()).hexdigest()
    user = user_service.create_user(
        data['username'], 
        data['email'], 
        password_hash,
        data.get('role', 'viewer')
    )
    return jsonify({'id': user.id, 'username': user.username, 'role': user.role}), 201

@app.route('/api/users/<user_id>/role', methods=['PUT'])
@admin_required
def update_user_role(user_id):
    data = request.get_json()
    role = data.get('role')
    if role not in ['viewer', 'analyst', 'admin']:
        return jsonify({'error': 'Invalid role'}), 400
    
    from models import UserRole
    if user_service.update_user_role(user_id, UserRole(role)):
        return jsonify({'message': 'Role updated'})
    return jsonify({'error': 'User not found'}), 404

# Financial Records
@app.route('/api/records', methods=['POST'])
@analyst_or_admin_required
def create_record():
    data = request.get_json()
    if not all(k in data for k in ['amount', 'type', 'category']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    from models import TransactionType
    if data['type'] not in [t.value for t in TransactionType]:
        return jsonify({'error': 'Invalid type'}), 400
    
    user_id = request.current_user['user_id']
    record = financial_service.create_record(
        data['amount'],
        data['type'],
        data['category'],
        data.get('notes', ''),
        user_id
    )
    return jsonify({
        'id': record.id,
        'amount': record.amount,
        'type': record.type,
        'category': record.category
    }), 201

@app.route('/api/records', methods=['GET'])
@viewer_or_higher_required
def list_records():
    user_id = request.current_user['user_id']
    filters = request.args
    records = financial_service.get_records(user_id, filters)
    return jsonify([{
        'id': r.id,
        'amount': r.amount,
        'type': r.type,
        'category': r.category,
        'date': r.date.isoformat(),
        'notes': r.notes
    } for r in records])

@app.route('/api/records/<record_id>', methods=['PUT', 'DELETE'])
@analyst_or_admin_required
def manage_record(record_id):
    user_id = request.current_user['user_id']
    
    if request.method == 'PUT':
        data = request.get_json()
        if financial_service.update_record(record_id, user_id, **data):
            return jsonify({'message': 'Record updated'})
        return jsonify({'error': 'Record not found'}), 404
    
    if request.method == 'DELETE':
        if financial_service.delete_record(record_id, user_id):
            return jsonify({'message': 'Record deleted'})
        return jsonify({'error': 'Record not found'}), 404

# Dashboard
@app.route('/api/dashboard', methods=['GET'])
@viewer_or_higher_required
def dashboard():
    user_id = request.current_user['user_id']
    summary = dashboard_service.get_summary(user_id)
    return jsonify(summary)

if __name__ == '__main__':
    app.run(debug=True)