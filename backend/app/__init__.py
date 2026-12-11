from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from app.config import Config

db = SQLAlchemy()

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    CORS(app)
    db.init_app(app)

    from app.routes.chat import chat_bp
    from app.routes.auth import auth_bp
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")

    @app.route("/")
    def health():
        return {"status": "ok"}

    with app.app_context():
        db.create_all()

    return app
