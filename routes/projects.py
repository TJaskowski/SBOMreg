from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from database import get_database
from parsers import ParseError, parse_uploaded_file

projects_bp = Blueprint("projects", __name__)
MAX_SHOWN_WARNINGS = 5


class ProjectForm:
    MAX_NAME_LENGTH = 100
    MAX_DESCRIPTION_LENGTH = 500

    def __init__(self, data=None):
        data = data or {}
        self.name = " ".join(data.get("name", "").split())
        self.description = data.get("description", "").strip()

    def validate(self, database):
        errors = []
        if not self.name:
            errors.append("Podaj nazwę projektu.")
        elif len(self.name) > self.MAX_NAME_LENGTH:
            errors.append(f"Nazwa projektu może mieć najwyżej {self.MAX_NAME_LENGTH} znaków.")
        elif database.project_name_exists(self.name):
            errors.append("Projekt o takiej nazwie już istnieje.")
        if len(self.description) > self.MAX_DESCRIPTION_LENGTH:
            errors.append(f"Opis może mieć najwyżej {self.MAX_DESCRIPTION_LENGTH} znaków.")
        return errors


def find_project_or_404(project_id):
    project = get_database().get_project(project_id)
    if project is None:
        abort(404)
    return project


def show_index(form, errors=None, status=200):
    projects = get_database().list_projects()
    page = render_template("index.html", projects=projects, form=form, errors=errors or [])
    return page, status


@projects_bp.route("/")
def index():
    return show_index(ProjectForm())


@projects_bp.route("/projekty/dodaj", methods=["POST"])
def add_project():
    form = ProjectForm(request.form)
    database = get_database()
    errors = form.validate(database)
    if errors:
        return show_index(form, errors, status=400)
    project_id = database.add_project(form.name, form.description)
    flash(f"Dodano projekt „{form.name}”.", "success")
    return redirect(url_for("projects.detail", project_id=project_id))


@projects_bp.route("/projekty/<int:project_id>")
def detail(project_id):
    project = find_project_or_404(project_id)
    components = get_database().list_components(project.id)
    return render_template("project_detail.html", project=project, components=components)


@projects_bp.route("/projekty/<int:project_id>/wgraj", methods=["POST"])
def upload_dependencies(project_id):
    project = find_project_or_404(project_id)
    uploaded = request.files.get("dependency_file")
    if uploaded is None or not uploaded.filename:
        flash("Wybierz plik do wgrania.", "error")
        return redirect(url_for("projects.detail", project_id=project.id))
    try:
        result = parse_uploaded_file(uploaded.filename, uploaded.read())
    except ParseError as error:
        flash(f"Nie wczytano pliku „{uploaded.filename}”. {error}", "error")
        return redirect(url_for("projects.detail", project_id=project.id))
    get_database().replace_components(project.id, result.ecosystem, result.dependencies)
    flash_upload_summary(uploaded.filename, result)
    return redirect(url_for("projects.detail", project_id=project.id))


def flash_upload_summary(filename, result):
    message = f"Wczytano plik „{filename}”: {len(result.dependencies)} komponentów ({result.ecosystem})."
    if result.uncheckable_count:
        message += f" Bez dokładnej wersji: {result.uncheckable_count}."
    flash(message, "success")
    for warning in result.warnings[:MAX_SHOWN_WARNINGS]:
        flash(warning, "warning")
    hidden = len(result.warnings) - MAX_SHOWN_WARNINGS
    if hidden > 0:
        flash(f"Pozostałe ostrzeżenia: {hidden}.", "warning")


@projects_bp.route("/projekty/<int:project_id>/usun", methods=["GET"])
def confirm_delete(project_id):
    project = find_project_or_404(project_id)
    return render_template("project_delete.html", project=project)


@projects_bp.route("/projekty/<int:project_id>/usun", methods=["POST"])
def delete_project(project_id):
    project = find_project_or_404(project_id)
    get_database().delete_project(project.id)
    flash(f"Usunięto projekt „{project.name}”.", "success")
    return redirect(url_for("projects.index"))
