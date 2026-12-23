import threading
import webbrowser

from flask import Flask
from flask_wtf.csrf import CSRFProtect

from config import Config
from routes import ALL_BLUEPRINTS

csrf = CSRFProtect()


def create_app(config=None):
    config = config or Config()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.secret_key
    app.config["MAX_CONTENT_LENGTH"] = config.max_upload_bytes
    app.config["MAX_UPLOAD_MB"] = config.MAX_UPLOAD_MB
    csrf.init_app(app)
    for blueprint in ALL_BLUEPRINTS:
        app.register_blueprint(blueprint)
    return app


def main():
    config = Config()
    app = create_app(config)
    print(f"Aplikacja działa pod adresem {config.base_url}")
    print("Aby zatrzymać, naciśnij Ctrl+C.")
    if config.open_browser:
        threading.Timer(1.0, webbrowser.open, args=[config.base_url]).start()
    app.run(host=config.HOST, port=config.port, debug=False)


if __name__ == "__main__":
    main()
