import socket
import sqlite3
import sys
import threading
import webbrowser

from flask import Flask
from flask_wtf.csrf import CSRFProtect

from config import Config
from database import Database
from routes import ALL_BLUEPRINTS

csrf = CSRFProtect()


def create_app(config=None):
    config = config or Config()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.secret_key
    app.config["MAX_CONTENT_LENGTH"] = config.max_upload_bytes
    app.config["MAX_UPLOAD_MB"] = config.MAX_UPLOAD_MB
    csrf.init_app(app)
    database = Database(config.database_path)
    database.init_schema()
    app.extensions["database"] = database
    for blueprint in ALL_BLUEPRINTS:
        app.register_blueprint(blueprint)
    return app


def port_in_use(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.5)
        return probe.connect_ex((host, port)) == 0


def main():
    config = Config()
    try:
        app = create_app(config)
    except (sqlite3.Error, OSError) as error:
        print(f"[BŁĄD] Nie można otworzyć bazy danych {config.database_path}: {error}")
        sys.exit(1)
    if port_in_use(config.HOST, config.port):
        print(f"[BŁĄD] Port {config.port} jest zajęty. Aplikacja może być już uruchomiona w innym oknie.")
        print("Zamknij tamto okno albo ustaw inny port w zmiennej SBOM_PORT.")
        sys.exit(1)
    print(f"Aplikacja działa pod adresem {config.base_url}")
    print("Aby zatrzymać, naciśnij Ctrl+C.")
    if config.open_browser:
        threading.Timer(1.0, webbrowser.open, args=[config.base_url]).start()
    app.run(host=config.HOST, port=config.port, debug=False)


if __name__ == "__main__":
    main()
