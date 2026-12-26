from dataclasses import dataclass
from datetime import datetime
from typing import Optional


def format_date(value):
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return value


@dataclass
class Project:
    id: int
    name: str
    description: str
    created_at: str
    last_checked_at: Optional[str] = None
    component_count: int = 0
    vulnerability_count: int = 0

    @property
    def created_display(self):
        return format_date(self.created_at)

    @property
    def last_checked_display(self):
        return format_date(self.last_checked_at) if self.last_checked_at else "Nie sprawdzono"


@dataclass
class Component:
    id: int
    project_id: int
    name: str
    version: str
    ecosystem: str
    purl: str
    checkable: bool


@dataclass
class Vulnerability:
    id: int
    component_id: int
    osv_id: str
    cve: str
    summary: str
    severity: str
    fixed_version: str
    status: str = "nowa"
    note: str = ""
