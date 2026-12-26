import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from flask import current_app

from models import Component, Project

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    last_checked_at TEXT
);

CREATE TABLE IF NOT EXISTS components (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    version TEXT NOT NULL DEFAULT '',
    ecosystem TEXT NOT NULL,
    purl TEXT NOT NULL DEFAULT '',
    checkable INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS vulnerabilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    component_id INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
    osv_id TEXT NOT NULL,
    cve TEXT NOT NULL DEFAULT '',
    summary TEXT NOT NULL DEFAULT '',
    severity TEXT NOT NULL DEFAULT '',
    fixed_version TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'nowa',
    note TEXT NOT NULL DEFAULT '',
    UNIQUE (component_id, osv_id)
);

CREATE INDEX IF NOT EXISTS idx_components_project ON components(project_id);
CREATE INDEX IF NOT EXISTS idx_vulnerabilities_component ON vulnerabilities(component_id);
"""

PROJECT_SELECT = """
SELECT p.id, p.name, p.description, p.created_at, p.last_checked_at,
    (SELECT COUNT(*) FROM components c WHERE c.project_id = p.id) AS component_count,
    (SELECT COUNT(*) FROM vulnerabilities v
        JOIN components c ON v.component_id = c.id
        WHERE c.project_id = p.id) AS vulnerability_count
FROM projects p
"""


class Database:
    def __init__(self, path):
        self.path = Path(path)

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def init_schema(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as connection, connection:
            connection.executescript(SCHEMA)

    def _execute(self, sql, params=()):
        with closing(self.connect()) as connection, connection:
            cursor = connection.execute(sql, params)
            return cursor.lastrowid, cursor.rowcount

    def _fetch_all(self, sql, params=()):
        with closing(self.connect()) as connection:
            return connection.execute(sql, params).fetchall()

    def _fetch_one(self, sql, params=()):
        with closing(self.connect()) as connection:
            return connection.execute(sql, params).fetchone()

    def add_project(self, name, description):
        created_at = datetime.now().isoformat(timespec="seconds")
        project_id, _ = self._execute(
            "INSERT INTO projects (name, description, created_at) VALUES (?, ?, ?)",
            (name, description, created_at),
        )
        return project_id

    def list_projects(self):
        rows = self._fetch_all(PROJECT_SELECT + " ORDER BY p.created_at DESC, p.id DESC")
        return [Project(**dict(row)) for row in rows]

    def get_project(self, project_id):
        row = self._fetch_one(PROJECT_SELECT + " WHERE p.id = ?", (project_id,))
        return Project(**dict(row)) if row else None

    def project_name_exists(self, name):
        row = self._fetch_one("SELECT 1 FROM projects WHERE name = ?", (name,))
        return row is not None

    def delete_project(self, project_id):
        _, deleted = self._execute("DELETE FROM projects WHERE id = ?", (project_id,))
        return deleted > 0

    def replace_components(self, project_id, ecosystem, dependencies):
        rows = [(project_id, item.name, item.version, item.ecosystem, int(item.checkable)) for item in dependencies]
        with closing(self.connect()) as connection, connection:
            connection.execute(
                "DELETE FROM components WHERE project_id = ? AND ecosystem = ?",
                (project_id, ecosystem),
            )
            connection.executemany(
                "INSERT INTO components (project_id, name, version, ecosystem, checkable) VALUES (?, ?, ?, ?, ?)",
                rows,
            )
            connection.execute("UPDATE projects SET last_checked_at = NULL WHERE id = ?", (project_id,))

    def list_components(self, project_id):
        rows = self._fetch_all(
            "SELECT id, project_id, name, version, ecosystem, purl, checkable FROM components "
            "WHERE project_id = ? ORDER BY ecosystem, name COLLATE NOCASE, version",
            (project_id,),
        )
        return [Component(**dict(row)) for row in rows]


def get_database():
    return current_app.extensions["database"]
