import ast
import io
import re
import subprocess
import sys
import tokenize
from collections.abc import Callable, Iterator, Sequence
from itertools import pairwise
from pathlib import Path

from catalog import AGENTS, HEADING, packages, updated

MAX_LINES = 400
MAX_COMMENTS = 2
CONFIG = {".toml", ".yml", ".yaml"}
SOURCE = {".py", ".sh", ".json"} | CONFIG
DIRECTIVE = re.compile(r"#\s*(noqa|type:|pyrefly:|pragma:|fmt:|ruff:|shellcheck\s)")
QUOTED = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
DOC_OWNERS = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
DASHES = re.compile(r"[\u2013\u2014]")
FROM = re.compile(r"FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(?P<stage>\S+))?", re.IGNORECASE)
EVENT = re.compile(r"[a-z][a-z0-9]*(_[a-z0-9]+)*")
LOG_METHODS = {"debug", "info", "warning", "error", "exception", "critical"}
CORE = {"domain", "ports", "application"}
IMPURE = {
    "http",
    "os",
    "pathlib",
    "random",
    "secrets",
    "shutil",
    "socket",
    "sqlite3",
    "ssl",
    "subprocess",
    "tempfile",
    "time",
    "urllib",
    "uuid",
}
CORE_STDLIB = sys.stdlib_module_names - IMPURE

type Rule = Callable[[Sequence[Path]], list[str]]


def tracked() -> list[Path]:
    listing = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [path for path in map(Path, listing.splitlines()) if path.is_file()]


def text_of(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ""


def dashes(files: Sequence[Path]) -> list[str]:
    return [
        f"{path}:{number}: em or en dash: use a hyphen, colon or parentheses"
        for path in files
        for number, line in enumerate(text_of(path).splitlines(), 1)
        if DASHES.search(line) is not None
    ]


def source_size(files: Sequence[Path]) -> list[str]:
    sizes = [(path, len(text_of(path).splitlines())) for path in files if path.suffix in SOURCE]
    return [
        f"{path}: {lines} lines: split it by responsibility (limit {MAX_LINES})"
        for path, lines in sizes
        if lines > MAX_LINES
    ]


def python_comments(code: str) -> list[tuple[int, str]]:
    tokens = tokenize.generate_tokens(io.StringIO(code).readline)
    return [(t.start[0], t.string) for t in tokens if t.type == tokenize.COMMENT]


def hash_comments(code: str) -> list[tuple[int, str]]:
    bare = [QUOTED.sub("", line) for line in code.splitlines()]
    found = [(number, re.search(r"(?:^|\s)(#.*)", line)) for number, line in enumerate(bare, 1)]
    return [(number, match[1]) for number, match in found if match is not None]


def docstrings(code: str) -> list[int]:
    return [
        node.body[0].lineno
        for node in ast.walk(ast.parse(code))
        if isinstance(node, DOC_OWNERS) and ast.get_docstring(node, clean=False) is not None
    ]


def file_comments(path: Path) -> list[str]:
    code = text_of(path)
    python = path.suffix == ".py"
    comments = [
        number
        for number, text in (python_comments(code) if python else hash_comments(code))
        if DIRECTIVE.match(text) is None and not (number == 1 and text.startswith("#!"))
    ]
    if path.suffix in CONFIG or path.name == "Dockerfile":
        return [f"{path}:{n}: comment in config: put the reason in docs/" for n in comments]
    problems = [
        f"{path}:{line}: docstring: names and types document the code"
        for line in (docstrings(code) if python else [])
    ]
    problems += [
        f"{path}:{after}: multi-line comment: one line, if it exists at all"
        for before, after in pairwise(comments)
        if after == before + 1
    ]
    if len(comments) > MAX_COMMENTS:
        problems.append(f"{path}: {len(comments)} comments (limit {MAX_COMMENTS})")
    return problems


def comments(files: Sequence[Path]) -> list[str]:
    checked = [p for p in files if p.suffix in {".py", ".sh"} | CONFIG or p.name == "Dockerfile"]
    return [problem for path in checked for problem in file_comments(path)]


def barrels(files: Sequence[Path]) -> list[str]:
    return [
        f"{path}: barrel file: keep it empty and import the concrete module"
        for path in files
        if path.name == "__init__.py" and len(text_of(path).strip()) > 0
    ]


def catalog(_files: Sequence[Path]) -> list[str]:
    agents = AGENTS.read_text(encoding="utf-8")
    if f"\n{HEADING}\n" not in agents:
        return [f'{AGENTS}: needs a "{HEADING}" section']
    if updated(agents) != agents:
        return [f"{AGENTS}: the catalog is stale: run `uv run python scripts/catalog.py`"]
    return []


def pins(files: Sequence[Path]) -> list[str]:
    found: list[str] = []
    for path in (path for path in files if path.name == "Dockerfile"):
        stages = {"scratch"}
        for number, line in enumerate(text_of(path).splitlines(), 1):
            match = FROM.match(line)
            if match is None:
                continue
            image, stage = str(match[1]), match["stage"]
            if "@sha256:" not in image and image not in stages:
                found.append(f"{path}:{number}: {image} is not pinned: add its @sha256 digest")
            stages.add(image if stage is None else stage)
    return found


def nodes(files: Sequence[Path], layers: set[str] | None = None) -> Iterator[tuple[Path, ast.AST]]:
    owned = packages()
    for path in files:
        if path.suffix != ".py" or path.parts[0] not in owned:
            continue
        if layers is None or path.parts[1] in layers:
            yield from ((path, node) for node in ast.walk(ast.parse(text_of(path))))


def core(files: Sequence[Path]) -> list[str]:
    found: list[str] = []
    for path, node in nodes(files, CORE):
        names: list[str] = []
        match node:
            case ast.Import():
                names = [alias.name for alias in node.names]
            case ast.ImportFrom(module=str(module)):
                names = [f"{module}.{alias.name}" for alias in node.names]
            case ast.Attribute(
                value=ast.Name(id="datetime" | "date"), attr="now" | "today" | "utcnow"
            ):
                found.append(f"{path}:{node.lineno}: core reads the clock: take it as an argument")
            case _:
                pass
        allowed = CORE_STDLIB | {path.parts[0]}
        found.extend(
            f"{path}: core imports {name}: put it behind a port"
            for name in names
            if name.partition(".")[0] not in allowed and not name.startswith("shared.errors.")
        )
    return found


def log_events(files: Sequence[Path]) -> list[str]:
    found: list[str] = []
    for path, node in nodes(files):
        match node:
            case ast.Call(func=ast.Attribute(value=ast.Name(id="log"), attr=attr), args=args) if (
                attr in LOG_METHODS
            ):
                match args:
                    case [ast.Constant(value=str(event))] if EVENT.fullmatch(event) is not None:
                        pass
                    case _:
                        found.append(
                            f"{path}:{node.lineno}: a log event is one snake_case literal:"
                            " put the values in extra"
                        )
            case _:
                pass
    return found


RULES: dict[str, Rule] = {
    "dashes": dashes,
    "source-size": source_size,
    "comments": comments,
    "barrels": barrels,
    "catalog": catalog,
    "pins": pins,
    "core": core,
    "log-events": log_events,
}


def main(selected: Sequence[str]) -> int:
    unknown = [name for name in selected if name not in RULES]
    if len(unknown) > 0:
        print(f"unknown rule {', '.join(unknown)}; rules: {', '.join(RULES)}", file=sys.stderr)
        return 2
    files = tracked()
    chosen = selected if len(selected) > 0 else list(RULES)
    violations = [f"[{name}] {v}" for name in chosen for v in RULES[name](files)]
    if len(violations) > 0:
        print("check-invariants: violations:\n", file=sys.stderr)
        print("\n".join(f"  {v}" for v in violations), file=sys.stderr)
        return 1
    print("check-invariants: no violations")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
