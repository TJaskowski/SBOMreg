import os
import secrets

from dotenv import load_dotenv


class Config:
    HOST = "127.0.0.1"
    DEFAULT_PORT = 5000
    MAX_UPLOAD_MB = 2

    def __init__(self):
        load_dotenv()
        self.secret_key = os.environ.get("SBOM_SECRET_KEY") or secrets.token_hex(32)
        self.port = self._read_port()
        self.open_browser = os.environ.get("SBOM_NO_BROWSER") != "1"

    @property
    def max_upload_bytes(self):
        return self.MAX_UPLOAD_MB * 1024 * 1024

    @property
    def base_url(self):
        return f"http://{self.HOST}:{self.port}/"

    def _read_port(self):
        value = os.environ.get("SBOM_PORT", str(self.DEFAULT_PORT))
        if value.isdigit() and 1024 <= int(value) <= 65535:
            return int(value)
        print(f"Nieprawidłowy port SBOM_PORT={value!r}. Używam {self.DEFAULT_PORT}.")
        return self.DEFAULT_PORT
