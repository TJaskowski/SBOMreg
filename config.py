import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent


class Config:
    HOST = "127.0.0.1"
    DEFAULT_PORT = 5000
    MAX_UPLOAD_MB = 2
    DEFAULT_DATABASE = BASE_DIR / "instance" / "sbomreg.db"

    def __init__(self, database_path=None):
        load_dotenv()
        self.database_path = self._resolve_path(database_path or os.environ.get("SBOM_DATABASE") or self.DEFAULT_DATABASE)
        self.secret_key = os.environ.get("SBOM_SECRET_KEY") or secrets.token_hex(32)
        self.port = self._read_port()
        self.open_browser = os.environ.get("SBOM_NO_BROWSER") != "1"

    @property
    def max_upload_bytes(self):
        return self.MAX_UPLOAD_MB * 1024 * 1024

    @property
    def base_url(self):
        return f"http://{self.HOST}:{self.port}/"

    def _resolve_path(self, value):
        path = Path(value)
        return path if path.is_absolute() else BASE_DIR / path

    def _read_port(self):
        value = os.environ.get("SBOM_PORT", str(self.DEFAULT_PORT))
        if value.isdigit() and 1024 <= int(value) <= 65535:
            return int(value)
        print(f"Nieprawidłowy port SBOM_PORT={value!r}. Używam {self.DEFAULT_PORT}.")
        return self.DEFAULT_PORT
