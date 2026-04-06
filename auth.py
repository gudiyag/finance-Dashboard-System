import jwt
from functools import wraps
from flask import request, jsonify
from config import Config
from models import UserRole

def generate_token(user_id, role):
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': jwt.decode(jwt.encode({}, Config.JWT_SECRET_KEY, algorithm='HS256'), Config.JWT_SECRET_KEY, algorithms=['HS256'])['exp'] + 3600
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')

def verify_token(token):
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def role_required(*required_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({'error': 'Token required'}), 401
            
            token = token.replace('Bearer ', '')
            payload = verify_token(token)
            if not payload:
                return jsonify({'error': 'Invalid token'}), 401
            
            user_role = payload.get('role')
            if user_role not in [role.value for role in required_roles]:
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            request.current_user = payload
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Role helpers
def admin_required(f):
    return role_required(UserRole.ADMIN)(f)

def analyst_or_admin_required(f):
    return role_required(UserRole.ANALYST, UserRole.ADMIN)(f)

def viewer_or_higher_required(f):
    return role_required(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN)(f)