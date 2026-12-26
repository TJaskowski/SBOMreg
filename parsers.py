import json
import re
from dataclasses import dataclass, field
from pathlib import PurePath

MAX_DEPENDENCIES = 10000
MAX_NAME_LENGTH = 214
MAX_VERSION_LENGTH = 100
MAX_WARNING_TEXT = 60


class ParseError(Exception):
    pass


@dataclass(frozen=True)
class Dependency:
    name: str
    version: str
    ecosystem: str
    checkable: bool


@dataclass
class ParseResult:
    ecosystem: str
    dependencies: list
    warnings: list = field(default_factory=list)

    @property
    def uncheckable_count(self):
        return sum(1 for dependency in self.dependencies if not dependency.checkable)


def shorten(text):
    return text if len(text) <= MAX_WARNING_TEXT else text[:MAX_WARNING_TEXT] + "…"


def decode_text(content):
    if not content:
        raise ParseError("Plik jest pusty.")
    if content.startswith((b"\xff\xfe", b"\xfe\xff")):
        return content.decode("utf-16", errors="replace")
    if b"\x00" in content:
        raise ParseError("Plik wygląda na binarny. Wgraj plik tekstowy.")
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ParseError("Plik musi być zapisany w kodowaniu UTF-8.")


class DependencyParser:
    ecosystem = ""
    extension = ""

    def parse(self, text):
        raise NotImplementedError

    @classmethod
    def for_filename(cls, filename):
        extension = PurePath(filename).suffix.lower()
        for parser_class in cls.__subclasses__():
            if parser_class.extension == extension:
                return parser_class()
        raise ParseError("Nieobsługiwany typ pliku. Wgraj plik requirements.txt lub package-lock.json.")

    def _finish(self, dependencies, warnings):
        valid = [item for item in dependencies if self._has_valid_length(item)]
        if len(valid) < len(dependencies):
            warnings.append(f"Pominięto zależności ze zbyt długą nazwą lub wersją: {len(dependencies) - len(valid)}.")
        unique = list(dict.fromkeys(valid))
        if not unique:
            raise ParseError("Nie znaleziono w pliku żadnych zależności.")
        if len(unique) > MAX_DEPENDENCIES:
            raise ParseError(f"Plik zawiera za dużo zależności. Limit to {MAX_DEPENDENCIES}.")
        return ParseResult(self.ecosystem, unique, warnings)

    def _has_valid_length(self, dependency):
        return len(dependency.name) <= MAX_NAME_LENGTH and len(dependency.version) <= MAX_VERSION_LENGTH


class RequirementsParser(DependencyParser):
    ecosystem = "PyPI"
    extension = ".txt"
    LINE_PATTERN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*(.*)$")
    OPERATOR_PATTERN = re.compile(r"^(===|==|~=|!=|<=|>=|<|>)")
    SPEC_PATTERN = re.compile(r"^[A-Za-z0-9.*+!<>=~,_-]+$")
    EXACT_PATTERN = re.compile(r"^===?([A-Za-z0-9][A-Za-z0-9._+!-]*)$")
    OPTION_PATTERN = re.compile(r"\s+--?[A-Za-z]")

    def parse(self, text):
        dependencies, warnings = [], []
        for number, line in self._logical_lines(text):
            if line.startswith("-"):
                warnings.append(f"Wiersz {number}: pominięto opcję „{shorten(line)}”.")
                continue
            dependency = self._parse_line(line)
            if dependency is None:
                warnings.append(f"Wiersz {number}: nie rozpoznano zapisu „{shorten(line)}”.")
            else:
                dependencies.append(dependency)
        return self._finish(dependencies, warnings)

    def _logical_lines(self, text):
        buffer, start = "", 1
        for number, raw_line in enumerate(text.splitlines(), start=1):
            line = self._strip_comment(raw_line).strip()
            if not buffer:
                start = number
            if line.endswith("\\"):
                buffer += line[:-1] + " "
                continue
            buffer += line
            if buffer.strip():
                yield start, buffer.strip()
            buffer = ""
        if buffer.strip():
            yield start, buffer.strip()

    def _strip_comment(self, line):
        if line.lstrip().startswith("#"):
            return ""
        return re.sub(r"\s+#.*$", "", line)

    def _parse_line(self, line):
        line = line.split(";", 1)[0]
        line = self.OPTION_PATTERN.split(line, maxsplit=1)[0].strip()
        match = self.LINE_PATTERN.match(line)
        if not match:
            return None
        name, _, spec = match.groups()
        name = self._normalize_name(name)
        spec = spec.replace(" ", "")
        if spec.startswith("@"):
            return Dependency(name, "", self.ecosystem, False)
        if spec and not (self.OPERATOR_PATTERN.match(spec) and self.SPEC_PATTERN.match(spec)):
            return None
        exact = self.EXACT_PATTERN.match(spec)
        if exact:
            return Dependency(name, exact.group(1), self.ecosystem, True)
        return Dependency(name, spec, self.ecosystem, False)

    def _normalize_name(self, name):
        return re.sub(r"[-_.]+", "-", name).lower()


class PackageLockParser(DependencyParser):
    ecosystem = "npm"
    extension = ".json"
    SUPPORTED_VERSIONS = (2, 3)
    VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.+-]+)?$")
    NAME_PATTERN = re.compile(r"^(@[a-z0-9~][a-z0-9._~-]*/)?[a-z0-9~][a-z0-9._~-]*$", re.IGNORECASE)

    def parse(self, text):
        packages = self._read_packages(text)
        dependencies, warnings = [], []
        for path, entry in packages.items():
            if not self._is_installed_package(path):
                continue
            if not isinstance(entry, dict):
                warnings.append(f"Pominięto nieprawidłowy wpis „{shorten(path)}”.")
                continue
            if entry.get("link"):
                continue
            dependency = self._to_dependency(path, entry)
            if dependency is None:
                warnings.append(f"Pominięto wpis o nieprawidłowej nazwie „{shorten(path)}”.")
            else:
                dependencies.append(dependency)
        return self._finish(dependencies, warnings)

    def _read_packages(self, text):
        data = self._load_json(text)
        version = data.get("lockfileVersion")
        if isinstance(version, bool):
            version = None
        if version == 1:
            raise ParseError("To plik package-lock.json w wersji 1. Obsługiwane są wersje 2 i 3. Wygeneruj plik ponownie poleceniem npm install (npm 7 lub nowszy).")
        if version not in self.SUPPORTED_VERSIONS:
            raise ParseError("Nie rozpoznano pliku package-lock.json. Brakuje pola lockfileVersion o wartości 2 lub 3.")
        packages = data.get("packages")
        if not isinstance(packages, dict):
            raise ParseError("W pliku package-lock.json brakuje sekcji „packages”.")
        return packages

    def _load_json(self, text):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            raise ParseError(f"Plik nie jest poprawnym plikiem JSON (błąd w wierszu {error.lineno}).")
        except RecursionError:
            raise ParseError("Plik JSON ma zbyt głęboko zagnieżdżoną strukturę.")
        if not isinstance(data, dict):
            raise ParseError("Plik JSON ma nieprawidłową strukturę.")
        return data

    def _is_installed_package(self, path):
        return path.startswith("node_modules/") or "/node_modules/" in path

    def _to_dependency(self, path, entry):
        name = entry.get("name") or path.rsplit("node_modules/", 1)[-1]
        if not isinstance(name, str) or not self.NAME_PATTERN.match(name):
            return None
        version = entry.get("version")
        version = version if isinstance(version, str) else ""
        checkable = bool(self.VERSION_PATTERN.match(version))
        return Dependency(name, version, self.ecosystem, checkable)


def parse_uploaded_file(filename, content):
    parser = DependencyParser.for_filename(filename)
    return parser.parse(decode_text(content))
