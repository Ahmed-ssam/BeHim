"""Shared helpers for BeHim scripts.

Standard library only (Python >= 3.10). Provides:

* ``validate(instance, schema)`` - a small JSON Schema (draft 2020-12) validator
  covering exactly the keyword subset BeHim's schemas use. Unsupported keywords
  raise ``SchemaError`` instead of being silently ignored, so the schemas can
  never drift beyond what is actually enforced.
* Path helpers for the skill directory, schemas and library.
* Style DNA semantic checks that JSON Schema cannot express.
* Library loading and profile Markdown checks.
* A deterministic YAML emitter for JSON-compatible data (export only).
* UTF-8 output: importing this module makes the script print UTF-8 everywhere.

Nothing here touches the network, spawns processes or evaluates code.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable

SKILL_DIR = Path(__file__).resolve().parent.parent
SCHEMA_DIR = SKILL_DIR / "schemas"
LIBRARY_DIR = SKILL_DIR / "library"
INDEX_PATH = LIBRARY_DIR / "index.json"
CATALOGUE_PATH = LIBRARY_DIR / "catalogue.json"

SUPPORTED_SCHEMA_MAJOR = 1
LIBRARY_CATEGORIES = ("movements", "graphic-movements", "digital-styles", "creators", "techniques")
MAX_JSON_BYTES = 2 * 1024 * 1024  # profiles are small; refuse anything absurd
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
CONFIDENCE_ORDER = ["unknown", "low", "medium", "high"]

PROFILE_REQUIRED_SECTIONS = (
    "Context",
    "Visual philosophy",
    "Distinctive characteristics",
    "Translation guidance",
    "Originality considerations",
    "Limitations",
    "References",
)
# Sections whose bullets must say where each claim comes from ([doc] or [interp]).
PROFILE_LABELLED_SECTIONS = ("Context", "Visual philosophy", "Distinctive characteristics")
# Bullets that are allowed without a label: explicit gaps, disagreements and cross-references.
_UNLABELLED_OK = re.compile(r"^\s*[-*]\s+(\*\*(Not documented|Only in|Where sources|Not covered)|See the )", re.I)
_URL_RE = re.compile(r"https?://[^\s<>\]]+")


class SchemaError(Exception):
    """The schema itself uses something this validator does not support."""


class InputError(Exception):
    """A user-supplied file could not be read or parsed."""


# --------------------------------------------------------------------------- IO

def utf8_output() -> None:
    """Make stdout and stderr write UTF-8, whatever the platform.

    Before Python 3.15, Windows writes piped or redirected output in the ANSI
    code page (cp1252). A library's en dash then comes out as a byte that isn't
    UTF-8, and a character outside that code page stops the script. Agents and
    the tests read BeHim's output as UTF-8, so every script prints UTF-8.
    Importing this module does it; a script that doesn't import it calls this.
    """
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", None) or "").lower().replace("-", "").replace("_", "")
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None or encoding == "utf8":
            continue
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass


utf8_output()


def load_json(path: str | os.PathLike[str]) -> Any:
    """Load a JSON file with a size limit and readable errors."""
    p = Path(path)
    if not p.is_file():
        raise InputError(f"{p}: file not found")
    size = p.stat().st_size
    if size > MAX_JSON_BYTES:
        raise InputError(f"{p}: file is {size} bytes; limit is {MAX_JSON_BYTES}")
    try:
        with p.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except UnicodeDecodeError as exc:
        raise InputError(f"{p}: not valid UTF-8 ({exc.reason})") from exc
    except json.JSONDecodeError as exc:
        raise InputError(f"{p}: invalid JSON at line {exc.lineno} column {exc.colno}: {exc.msg}") from exc


def dump_json(data: Any) -> str:
    """Deterministic JSON text (sorted keys off: we keep author order, 2-space indent)."""
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


_schema_cache: dict[str, Any] = {}


def load_schema(name: str) -> Any:
    """Load a schema from the skill's schemas/ folder by file name."""
    if name not in _schema_cache:
        _schema_cache[name] = load_json(SCHEMA_DIR / name)
    return _schema_cache[name]


# -------------------------------------------------------------------- validator

_ANNOTATIONS = {"$schema", "$id", "title", "description", "$comment", "default", "examples", "$defs", "_comment"}
_SUPPORTED = _ANNOTATIONS | {
    "$ref", "type", "enum", "const", "required", "properties", "additionalProperties",
    "items", "minItems", "maxItems", "uniqueItems", "pattern", "minLength", "maxLength",
    "minimum", "maximum", "oneOf", "anyOf", "allOf",
}


def _type_ok(value: Any, typ: str) -> bool:
    if typ == "null":
        return value is None
    if typ == "boolean":
        return isinstance(value, bool)
    if typ == "integer":
        if isinstance(value, bool):
            return False
        return isinstance(value, int) or (isinstance(value, float) and value.is_integer())
    if typ == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if typ == "string":
        return isinstance(value, str)
    if typ == "array":
        return isinstance(value, list)
    if typ == "object":
        return isinstance(value, dict)
    raise SchemaError(f"unknown type '{typ}'")


def _resolve_ref(ref: str, root: Any) -> Any:
    if not ref.startswith("#/"):
        raise SchemaError(f"only in-document $ref is supported, got '{ref}'")
    node = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            raise SchemaError(f"unresolvable $ref '{ref}'")
        node = node[part]
    return node


def _short(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 60 else text[:57] + "..."


def validate(instance: Any, schema: Any, root: Any | None = None, path: str = "$") -> list[str]:
    """Validate ``instance`` against ``schema``. Returns a list of error strings (empty = valid)."""
    if root is None:
        root = schema
    if schema is True or schema == {}:
        return []
    if schema is False:
        return [f"{path}: no value is allowed here"]
    if not isinstance(schema, dict):
        raise SchemaError(f"schema at {path} must be an object or boolean")

    unknown = set(schema) - _SUPPORTED
    if unknown:
        raise SchemaError(f"unsupported schema keyword(s) {sorted(unknown)} at {path}")

    errors: list[str] = []

    if "$ref" in schema:
        errors += validate(instance, _resolve_ref(schema["$ref"], root), root, path)

    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(instance, t) for t in types):
            return errors + [f"{path}: expected {' or '.join(types)}, got {type(instance).__name__} {_short(instance)}"]

    if "enum" in schema and instance not in schema["enum"]:
        allowed = ", ".join(json.dumps(v) for v in schema["enum"])
        errors.append(f"{path}: {_short(instance)} is not one of [{allowed}]")

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: must equal {_short(schema['const'])}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']} characters")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: longer than {schema['maxLength']} characters")
        if "pattern" in schema and re.search(schema["pattern"], instance) is None:
            errors.append(f"{path}: {_short(instance)} does not match pattern {schema['pattern']}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} is less than minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} is greater than maximum {schema['maximum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: needs at least {schema['minItems']} item(s), has {len(instance)}")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: allows at most {schema['maxItems']} item(s), has {len(instance)}")
        if schema.get("uniqueItems"):
            seen: set[str] = set()
            for i, item in enumerate(instance):
                key = json.dumps(item, sort_keys=True)
                if key in seen:
                    errors.append(f"{path}[{i}]: duplicate item {_short(item)}")
                seen.add(key)
        if "items" in schema:
            for i, item in enumerate(instance):
                errors += validate(item, schema["items"], root, f"{path}[{i}]")

    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required property '{key}'")
        props = schema.get("properties", {})
        for key, value in instance.items():
            if key in props:
                errors += validate(value, props[key], root, f"{path}.{key}")
            elif "additionalProperties" in schema:
                extra = schema["additionalProperties"]
                if extra is False:
                    hint = ""
                    close = [p for p in props if p.lower().replace("_", "") == key.lower().replace("_", "").replace("-", "")]
                    if close:
                        hint = f" (did you mean '{close[0]}'?)"
                    errors.append(f"{path}: unexpected property '{key}'{hint}")
                elif isinstance(extra, dict):
                    errors += validate(value, extra, root, f"{path}.{key}")

    for keyword in ("allOf", "anyOf", "oneOf"):
        if keyword not in schema:
            continue
        results = [validate(instance, sub, root, path) for sub in schema[keyword]]
        passed = sum(1 for r in results if not r)
        if keyword == "allOf":
            for r in results:
                errors += r
        elif keyword == "anyOf" and passed == 0:
            errors.append(f"{path}: does not match any allowed shape")
        elif keyword == "oneOf" and passed != 1:
            errors.append(f"{path}: must match exactly one allowed shape (matched {passed})")

    return errors


# ------------------------------------------------------------ DNA semantics

def iter_traits(dna: dict) -> Iterable[tuple[str, dict]]:
    """Yield ('category.trait', trait_object) for every trait in visual_language."""
    for cat, traits in (dna.get("visual_language") or {}).items():
        if not isinstance(traits, dict):
            continue
        for name, trait in traits.items():
            if isinstance(trait, dict) and ("value" in trait or name == "palette"):
                yield f"{cat}.{name}", trait


def semantic_checks(dna: dict, strict: bool = False) -> tuple[list[str], list[str]]:
    """Checks JSON Schema cannot express. Returns (errors, warnings).

    ``strict`` applies the library quality gate (>= 3 categories and >= 3 principles).
    """
    errors: list[str] = []
    warnings: list[str] = []
    refs = dna.get("references") or []
    ref_ids = [r.get("id") for r in refs if isinstance(r, dict)]
    dupes = sorted({r for r in ref_ids if ref_ids.count(r) > 1})
    if dupes:
        errors.append(f"$.references: duplicate reference id(s) {dupes}")
    known = set(ref_ids)

    for rid in (dna.get("source") or {}).get("reference_ids", []) or []:
        if rid not in known:
            errors.append(f"$.source.reference_ids: '{rid}' is not defined in $.references")

    def check_evidence(ev: Any, where: str) -> None:
        if not isinstance(ev, dict):
            return
        src = ev.get("source")
        if isinstance(src, str) and src.startswith("ref-") and src not in known:
            errors.append(f"{where}.evidence.source: '{src}' is not defined in $.references")
        if ev.get("kind") == "documented" and ev.get("method") not in (None, "documented_source", "user_stated"):
            warnings.append(f"{where}.evidence: kind 'documented' usually pairs with method 'documented_source' or 'user_stated'")

    for path, trait in iter_traits(dna):
        check_evidence(trait.get("evidence"), f"$.visual_language.{path}")
    for i, pr in enumerate(dna.get("principles") or []):
        if isinstance(pr, dict):
            check_evidence(pr.get("evidence"), f"$.principles[{i}]")

    vl = dna.get("visual_language") or {}
    motion = vl.get("motion") or {}
    dur = (motion.get("duration_ms") or {}).get("value")
    if isinstance(dur, dict) and isinstance(dur.get("min"), int) and isinstance(dur.get("max"), int):
        if dur["min"] > dur["max"]:
            errors.append("$.visual_language.motion.duration_ms: min is greater than max")
    has_motion_traits = any(k for k in motion if k != "applicable")
    if has_motion_traits and motion.get("applicable") is False:
        errors.append("$.visual_language.motion: traits are set but applicable is false")
    if has_motion_traits and motion.get("applicable") is not False and "reduced_motion" not in motion:
        warnings.append("$.visual_language.motion: no reduced_motion strategy (required by the Digital Experience engine)")

    palette = (vl.get("color") or {}).get("palette")
    if isinstance(palette, dict):
        method = (palette.get("evidence") or {}).get("method")
        if any("share" in s for s in palette.get("swatches", []) if isinstance(s, dict)) and method not in ("palette_extraction", "measurement"):
            errors.append("$.visual_language.color.palette: 'share' values must come from a measurement (evidence.method palette_extraction or measurement)")

    statements = [p.get("statement", "").strip().lower() for p in dna.get("principles") or [] if isinstance(p, dict)]
    if len(statements) != len(set(statements)):
        warnings.append("$.principles: duplicate statements")

    for i, dec in enumerate((dna.get("blend") or {}).get("decisions") or []):
        if isinstance(dec, dict) and dec.get("review"):
            msg = f"$.blend.decisions[{i}] ({dec.get('trait')}): unresolved review note: {dec['review'][:80]}"
            (errors if strict else warnings).append(msg)

    if strict:
        cats = [c for c, v in vl.items() if isinstance(v, dict) and any(k != "applicable" for k in v)]
        if len(cats) < 3:
            errors.append(f"$.visual_language: library profiles need >= 3 populated categories, found {len(cats)}")
        if len(statements) < 3:
            errors.append(f"$.principles: library profiles need >= 3 principles, found {len(statements)}")
        if not dna.get("avoid"):
            warnings.append("$.avoid: no anti-patterns listed")
    return errors, warnings


def check_schema_version(dna: dict) -> list[str]:
    ver = dna.get("schema_version")
    if not isinstance(ver, str):
        return []
    major = ver.split(".")[0]
    if major.isdigit() and int(major) != SUPPORTED_SCHEMA_MAJOR:
        return [f"$.schema_version: major version {major} is not supported (this validator supports {SUPPORTED_SCHEMA_MAJOR}.x); see docs/STYLE_DNA_SPECIFICATION.md#migration"]
    return []


def validate_dna(dna: Any, strict: bool = False) -> tuple[list[str], list[str]]:
    """Full Style DNA validation: version gate, schema, semantics."""
    if not isinstance(dna, dict):
        return ["$: Style DNA must be a JSON object"], []
    errors = check_schema_version(dna)
    if errors:
        return errors, []
    errors = validate(dna, load_schema("style-dna.schema.json"))
    warnings: list[str] = []
    if not errors:
        sem_err, warnings = semantic_checks(dna, strict=strict)
        errors += sem_err
    return errors, warnings


# --------------------------------------------------------------- library

def markdown_sections(text: str) -> dict[str, str]:
    """Map level-2 heading text -> section body."""
    sections: dict[str, str] = {}
    current = None
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if current is not None:
                sections[current] = "\n".join(buf)
            current, buf = m.group(1), []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf)
    return sections


def _norm_url(url: str) -> str:
    url = url.rstrip(".,;")
    while url.endswith(")") and url.count("(") < url.count(")"):
        url = url[:-1].rstrip(".,;")
    return url.rstrip("/").lower()


def research_file_checks(prof: dict, md_name: str, text: str) -> tuple[list[str], list[str]]:
    """Cross-check a profile's research .md against its JSON. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    sections = markdown_sections(text)
    for name in PROFILE_REQUIRED_SECTIONS:
        if name not in sections:
            errors.append(f"{md_name}: missing section '## {name}'")

    status = prof["review"]["status"]
    m = re.search(r"Review:\s*\**\s*(draft|reviewed|published)", text, flags=re.I)
    if not m:
        warnings.append(f"{md_name}: header has no 'Review: <status>' line")
    elif m.group(1).lower() != status:
        errors.append(f"{md_name}: header says '{m.group(1).lower()}' but the JSON review status is '{status}'")

    refs_body = sections.get("References", "")
    cited = re.findall(r"^\s*[-*]\s+.*https?://", refs_body, flags=re.M)
    if status in ("reviewed", "published") and len(cited) < 2:
        errors.append(f"{md_name}: reviewed/published profiles need >= 2 references with URLs, found {len(cited)}")
    md_urls = {_norm_url(u) for u in _URL_RE.findall(refs_body)}
    json_urls = {_norm_url(r["url"]) for r in prof["dna"].get("references", []) if r.get("url")}
    for url in sorted(json_urls - md_urls):
        errors.append(f"{md_name}: JSON reference {url} is not listed under '## References'")
    for url in sorted(md_urls - json_urls):
        errors.append(f"{md_name}: '## References' lists {url}, which is not a JSON reference")

    # Top-level bullets only: indented sub-bullets inherit their parent's label.
    for name in PROFILE_LABELLED_SECTIONS:
        for line in sections.get(name, "").splitlines():
            if not re.match(r"^[-*]\s+", line):
                continue
            if "[doc" not in line and "[interp" not in line and not _UNLABELLED_OK.match(line):
                warnings.append(f"{md_name}: '## {name}' bullet has no [doc]/[interp] label: {line.strip()[:70]}")
    return errors, warnings


def iter_profile_files(library_dir: Path = LIBRARY_DIR) -> list[Path]:
    files: list[Path] = []
    for cat in LIBRARY_CATEGORIES:
        d = library_dir / cat
        if d.is_dir():
            files += sorted(d.glob("*.json"))
    return files


def validate_profile(path: Path) -> tuple[dict | None, list[str], list[str]]:
    """Validate one library profile (.json + sibling .md). Returns (profile, errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    try:
        prof = load_json(path)
    except InputError as exc:
        return None, [str(exc)], []
    if not isinstance(prof, dict):
        return None, [f"{path.name}: profile must be a JSON object"], []

    errors += [f"{path.name}: {e}" for e in validate(prof, load_schema("style-profile.schema.json"))]
    if errors:
        return prof, errors, warnings

    if prof["id"] != path.stem:
        errors.append(f"{path.name}: id '{prof['id']}' must match the file name")
    dna = prof["dna"]
    if dna.get("id") != prof["id"]:
        errors.append(f"{path.name}: dna.id must equal profile id")
    d_err, d_warn = validate_dna(dna, strict=True)
    errors += [f"{path.name}: dna{e[1:]}" for e in d_err]
    warnings += [f"{path.name}: dna{w[1:]}" for w in d_warn]

    if prof["kind"] == "creator":
        if "creator" not in prof:
            errors.append(f"{path.name}: kind 'creator' requires a 'creator' block")
        elif prof["creator"]["living"] and dna.get("originality", {}).get("mode") != "principle_only":
            errors.append(f"{path.name}: living creators must use originality.mode 'principle_only'")
    elif "creator" in prof:
        errors.append(f"{path.name}: 'creator' block is only allowed for kind 'creator'")

    md = path.with_suffix(".md")
    if not md.is_file():
        errors.append(f"{path.name}: missing research file {md.name}")
    else:
        md_err, md_warn = research_file_checks(prof, md.name, md.read_text(encoding="utf-8"))
        errors += md_err
        warnings += md_warn
        if prof["review"]["status"] in ("reviewed", "published") and "reviewed_on" not in prof["review"]:
            errors.append(f"{path.name}: review.reviewed_on is required once reviewed")
    return prof, errors, warnings


def load_library(library_dir: Path = LIBRARY_DIR) -> tuple[list[tuple[Path, dict]], list[str], list[str]]:
    """Validate every profile and cross-check relations. Returns (profiles, errors, warnings)."""
    profiles: list[tuple[Path, dict]] = []
    errors: list[str] = []
    warnings: list[str] = []
    for f in iter_profile_files(library_dir):
        prof, e, w = validate_profile(f)
        errors += e
        warnings += w
        if prof is not None and not e:
            profiles.append((f, prof))
    ids = [p["id"] for _, p in profiles]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"duplicate profile id '{dup}'")
    known = set(ids)
    for f, p in profiles:
        for rel, targets in p.get("relations", {}).items():
            for t in targets:
                if t not in known:
                    errors.append(f"{f.name}: relations.{rel} -> '{t}' does not exist in the library")
                if t == p["id"]:
                    errors.append(f"{f.name}: relations.{rel} points to itself")
    return profiles, errors, warnings


def index_entry(path: Path, prof: dict, library_dir: Path = LIBRARY_DIR) -> dict:
    return {
        "id": prof["id"],
        "name": prof["name"],
        "aliases": prof.get("aliases", []),
        "kind": prof["kind"],
        "era": prof.get("era", {}),
        "summary": prof["summary"],
        "tags": prof["tags"],
        "mediums": prof["mediums"],
        "relations": {k: v for k, v in sorted(prof.get("relations", {}).items()) if v},
        "status": prof["review"]["status"],
        "path": path.relative_to(library_dir).as_posix(),
    }


def build_index(profiles: list[tuple[Path, dict]], library_dir: Path = LIBRARY_DIR) -> dict:
    entries = sorted((index_entry(p, prof, library_dir) for p, prof in profiles), key=lambda e: e["id"])
    return {"index_version": 1, "count": len(entries), "profiles": entries}


# --------------------------------------------------------------- custom roots

def custom_roots(project_dir: Path | None = None) -> list[tuple[str, Path]]:
    """Ordered lookup roots for user (custom) profiles. Never inside the skill."""
    roots: list[tuple[str, Path]] = []
    env = os.environ.get("BEHIM_HOME")
    if env:
        roots.append(("env", Path(env).expanduser() / "styles"))
    roots.append(("project", (project_dir or Path.cwd()) / ".behim" / "styles"))
    roots.append(("personal", Path.home() / ".behim" / "styles"))
    return roots


def require_slug(value: str, what: str = "id") -> str:
    if not SLUG_RE.match(value or "") or len(value) > 64:
        raise InputError(f"{what} '{value}' must be lowercase kebab-case (a-z, 0-9, '-'), max 64 chars")
    return value


# ---------------------------------------------------------------------- YAML

_YAML_PLAIN = re.compile(r"^[A-Za-z_][A-Za-z0-9_ .\-/]*$")
_YAML_RESERVED = {"true", "false", "yes", "no", "on", "off", "null", "y", "n", "~"}


def _yaml_scalar(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return json.dumps(v)
    s = str(v)
    if _YAML_PLAIN.match(s) and s.lower() not in _YAML_RESERVED and not s.endswith(" ") and ": " not in s:
        return s
    return json.dumps(s, ensure_ascii=False)  # JSON strings are valid YAML double-quoted scalars


def to_yaml(data: Any, indent: int = 0) -> str:
    """Emit JSON-compatible data as block YAML. Deterministic; no external dependency."""
    pad = "  " * indent
    lines: list[str] = []
    if isinstance(data, dict):
        if not data:
            return pad + "{}\n"
        for k, v in data.items():
            key = _yaml_scalar(k)
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}{key}:\n{to_yaml(v, indent + 1)}")
            else:
                lines.append(f"{pad}{key}: {_yaml_scalar(v) if not isinstance(v, (dict, list)) else ('{}' if isinstance(v, dict) else '[]')}\n")
        return "".join(lines)
    if isinstance(data, list):
        if not data:
            return pad + "[]\n"
        for item in data:
            if isinstance(item, (dict, list)) and item:
                body = to_yaml(item, indent + 1)
                first, _, rest = body.partition("\n")
                lines.append(f"{pad}- {first.lstrip()}\n{rest}")
            else:
                lines.append(f"{pad}- {_yaml_scalar(item) if not isinstance(item, (dict, list)) else ('{}' if isinstance(item, dict) else '[]')}\n")
        return "".join(lines)
    return pad + _yaml_scalar(data) + "\n"
