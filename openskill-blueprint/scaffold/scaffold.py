#!/usr/bin/env python3
"""scaffold.py — generator voor de OpenSkill-blauwdruk.

Twee subcommando's:
  init-pipeline  kopieert templates/_shared/  → <root>  (gedeelde firewall, 1× per project)
  new-skill      kopieert templates/<oracle>-skill/ → <root>  (per skill: code | agentic)

Substitutie-regels:
  * pad-segmenten/bestandsnamen:  __id__  → skill_id  (en {{KEY}} in paden)
  * bestandsinhoud:               {{KEY}} → waarde uit de context
  * trailing  .tmpl  wordt gestript
  * onbekende {{KEY}} blijven letterlijk staan (geen stille leegmaak)

Context-keys: SKILL_ID, VERSION, ORACLE_TYPE, PROJECT_NAME, DATE.
De double-brace ({{ }}) is bewust gekozen zodat placeholders nooit botsen met
Python's single-brace set-/f-string-syntax in de runtime-modules.

Voorbeeld:
  python scaffold.py init-pipeline --root ../my-project --project-name my-project
  python scaffold.py new-skill --root ../my-project --skill-id fib --oracle-type code
  python scaffold.py new-skill --root ../my-project --skill-id summarize --oracle-type agentic
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

try:
    import datetime

    _TODAY = datetime.date.today().isoformat()
except Exception:  # pragma: no cover
    _TODAY = "1970-01-01"

TEMPLATES = Path(__file__).resolve().parent / "templates"
_SKILL_ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
_PLACEHOLDER_RE = re.compile(r"\{\{(\w+)\}\}")
_TMPL_SUFFIX = ".tmpl"


def _subst_text(text: str, ctx: dict) -> str:
    return _PLACEHOLDER_RE.sub(lambda m: ctx.get(m.group(1), m.group(0)), text)


def _subst_path(rel: Path, ctx: dict) -> Path:
    sid = ctx.get("SKILL_ID")
    parts = []
    for seg in rel.parts:
        if sid:
            seg = seg.replace("__id__", sid)
        parts.append(_subst_text(seg, ctx))
    new = Path(*parts) if parts else rel
    if new.name.endswith(_TMPL_SUFFIX):
        new = new.with_name(new.name[: -len(_TMPL_SUFFIX)])
    return new


def _iter_files(base: Path):
    for p in sorted(base.rglob("*")):
        if p.is_file():
            yield p


def _copy_tree(src_base: Path, dst_root: Path, ctx: dict, *, force: bool) -> list[Path]:
    if not src_base.is_dir():
        raise FileNotFoundError(f"template-map ontbreekt: {src_base}")
    planned: list[tuple[Path, Path]] = []
    for src in _iter_files(src_base):
        rel = src.relative_to(src_base)
        planned.append((src, dst_root / _subst_path(rel, ctx)))

    if not force:
        conflicts = [str(o) for _, o in planned if o.exists()]
        if conflicts:
            raise FileExistsError(
                "doel bestaat al (gebruik --force om te overschrijven):\n  "
                + "\n  ".join(conflicts)
            )

    written: list[Path] = []
    for src, out in planned:
        out.parent.mkdir(parents=True, exist_ok=True)
        text = src.read_text(encoding="utf-8")
        out.write_text(_subst_text(text, ctx), encoding="utf-8", newline="\n")
        written.append(out)
    return written


def _chmod_bin(root: Path) -> None:
    bin_dir = root / "bin"
    if not bin_dir.is_dir():
        return
    for p in bin_dir.iterdir():
        if p.is_file() and not p.name.endswith(".ps1"):
            try:
                os.chmod(p, 0o755)
            except OSError:  # pragma: no cover - Windows/permissies
                pass


def init_pipeline(root, *, project_name=None, date=None, force=False) -> list[Path]:
    root = Path(root).resolve()
    ctx = {"PROJECT_NAME": project_name or root.name, "DATE": date or _TODAY}
    written = _copy_tree(TEMPLATES / "_shared", root, ctx, force=force)
    _chmod_bin(root)
    return written


def new_skill(
    root, *, skill_id, oracle_type, version=1, project_name=None, date=None, force=False
) -> list[Path]:
    if not _SKILL_ID_RE.match(skill_id):
        raise ValueError(f"skill-id moet snake_case zijn ([a-z][a-z0-9_]*): {skill_id!r}")
    if oracle_type not in ("code", "agentic"):
        raise ValueError(f"oracle-type moet 'code' of 'agentic' zijn: {oracle_type!r}")
    root = Path(root).resolve()
    ctx = {
        "SKILL_ID": skill_id,
        "VERSION": str(version),
        "ORACLE_TYPE": oracle_type,
        "PROJECT_NAME": project_name or root.name,
        "DATE": date or _TODAY,
    }
    return _copy_tree(TEMPLATES / f"{oracle_type}-skill", root, ctx, force=force)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="scaffold.py", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("init-pipeline", help="kopieer de gedeelde firewall naar <root>")
    a.add_argument("--root", required=True)
    a.add_argument("--project-name")
    a.add_argument("--date")
    a.add_argument(
        "--oracle-types",
        default="code,agentic",
        help="informatief; _shared ondersteunt altijd beide oracle-types",
    )
    a.add_argument("--force", action="store_true")

    b = sub.add_parser("new-skill", help="scaffold één skill (code | agentic)")
    b.add_argument("--root", required=True)
    b.add_argument("--skill-id", required=True)
    b.add_argument("--oracle-type", required=True, choices=["code", "agentic"])
    b.add_argument("--version", type=int, default=1)
    b.add_argument("--project-name")
    b.add_argument("--date")
    b.add_argument("--force", action="store_true")
    return p


def main(argv=None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.cmd == "init-pipeline":
            written = init_pipeline(
                args.root, project_name=args.project_name, date=args.date, force=args.force
            )
        else:
            written = new_skill(
                args.root,
                skill_id=args.skill_id,
                oracle_type=args.oracle_type,
                version=args.version,
                project_name=args.project_name,
                date=args.date,
                force=args.force,
            )
    except (ValueError, FileExistsError, FileNotFoundError) as exc:
        print(f"FOUT: {exc}", file=sys.stderr)
        return 2
    print(f"OK: {len(written)} bestand(en) geschreven onder {Path(args.root).resolve()}")
    for w in written:
        print(f"  {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
