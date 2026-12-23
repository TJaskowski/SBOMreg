from flask import Blueprint, current_app, render_template

errors_bp = Blueprint("errors", __name__)


def show_error(message, status):
    return render_template("error.html", message=message), status


@errors_bp.app_errorhandler(404)
def not_found(error):
    return show_error("Nie znaleziono strony.", 404)


@errors_bp.app_errorhandler(413)
def too_large(error):
    limit_mb = current_app.config["MAX_UPLOAD_MB"]
    return show_error(f"Plik jest za duży. Maksymalny rozmiar to {limit_mb} MB.", 413)


@errors_bp.app_errorhandler(500)
def server_error(error):
    return show_error("Wystąpił nieoczekiwany błąd. Spróbuj ponownie.", 500)
