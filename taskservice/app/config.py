from dataclasses import dataclass
from os import getenv
from dotenv import load_dotenv

@dataclass
class TaskServiceConfig:
    load_dotenv('/app/.env')
    DB_PATH = '/app/tasks.db'
    REMOTE_STORAGE_TOKEN = getenv('REMOTE_STORAGE_TOKEN')
    
config = TaskServiceConfig()

def create_app():
    from flask import Flask
    from .utils.json_provider import CustomJSONProvider
    from .models import init_db
    app = Flask(__name__)

    # Инициализация БД
    init_db()

    # Настройка JSON провайдера
    app.json = CustomJSONProvider(app)

    from .routes.tasks import tasks_bp
    from .routes.comments import comments_bp
    from .routes.tags import tags_bp
    from .routes.remote import remote_bp
    from .routes.priority import priority_bp

    app.register_blueprint(tasks_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(tags_bp)
    app.register_blueprint(remote_bp)
    app.register_blueprint(priority_bp)

    return app