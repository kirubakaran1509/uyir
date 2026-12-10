from functools import wraps
from flask import request, jsonify, g
import jwt
from app.config import Config


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({'error': 'missing or malformed Authorization header'}), 401

        token = auth_header.split(' ', 1)[1].strip()
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'invalid token'}), 401

        g.user_id = payload.get('user_id')
        if not g.user_id:
            return jsonify({'error': 'invalid token'}), 401

        return f(*args, **kwargs)
    return decorated
