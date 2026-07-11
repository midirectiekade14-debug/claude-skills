#!/usr/bin/env python3
"""selftest.py — regressie-check voor de scaffold-generator.

Genereert BEIDE skill-types naar een wegwerp-tempmap en bewijst:
  1. init-pipeline + new-skill (code, agentic) draaien zonder fout.
  2. Pad-substitutie klopt (__id__ → skill_id, .tmpl gestript) en de verwachte
     bestanden bestaan; geen achtergebleven {{...}}-placeholders waar dan ook.
  3. Alle gegenereerde .py parsen schoon (ast.parse).
  4. skills.anchors.validate_mapping: schone code- én agentic-anchors geaccepteerd,
     misvormde anchors afgewezen; gegenereerde anchors-files valideren schoon (PyYAML).
  5. skills.runner.validate_suite_source: lekkende suite afgewezen, schone geaccepteerd.
  6. skills.registry.check_contract: goed module ok, slecht module afgewezen.
  7. (optioneel) end-to-end pytest-smoke (vereist pytest + PyYAML): de gegenereerde
     registry + conftest + skill.py laden en draaien samen.

Exit-code 0 = groen. Run: python selftest.py
"""

from __future__ import annotations

import ast
import importlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # zodat 'import scaffold' werkt
import scaffold  # noqa: E402


def _fail(msg: str):
    print(f"\nFAIL: {msg}")
    raise SystemExit(1)


def _ok(msg: str):
    print(f"  ok: {msg}")


def _skip(msg: str):
    print(f"  skip: {msg}")


def main() -> int:
    print("scaffold-selftest")
    tmp = Path(tempfile.mkdtemp(prefix="openskill_selftest_"))
    try:
        root = tmp / "proj"

        # 1. generatie ----------------------------------------------------------
        scaffold.init_pipeline(root, project_name="selftest_proj", date="2026-06-13")
        scaffold.new_skill(root, skill_id="demo_code", oracle_type="code", date="2026-06-13")
        scaffold.new_skill(root, skill_id="demo_agentic", oracle_type="agentic", date="2026-06-13")
        _ok("init-pipeline + new-skill (code, agentic) gegenereerd")

        # 2. pad-substitutie + verwachte bestanden ------------------------------
        expect = [
            ".claude/verifier-settings.json",
            ".claude/judge-settings.json",
            "bin/skill-verify",
            "bin/skill-judge",
            "bin/skill-verify.ps1",
            "src/skills/__init__.py",
            "src/skills/types.py",
            "src/skills/contract.py",
            "src/skills/anchors.py",
            "src/skills/runner.py",
            "src/skills/registry.py",
            "src/skills/sandbox/__init__.py",
            "skills-library/test-suites/conftest.py",
            "skills-library/anchors/demo_code.yaml",
            "skills-library/skills/demo_code/manifest.yaml",
            "skills-library/skills/demo_code/v1/skill.py",
            "skills-library/skills/demo_code/v1/meta.yaml",
            "skills-library/test-suites/demo_code/v1/.gitkeep",
            "skills-library/anchors/demo_agentic.yaml",
            "skills-library/skills/demo_agentic/manifest.yaml",
            "skills-library/skills/demo_agentic/v1/SKILL.md",
            "skills-library/skills/demo_agentic/v1/meta.yaml",
        ]
        missing = [p for p in expect if not (root / p).exists()]
        if missing:
            _fail("ontbrekende bestanden:\n  " + "\n  ".join(missing))
        if (root / "skills-library/skills/__id__").exists():
            _fail("__id__ niet gesubstitueerd in pad")
        # geen .tmpl-restanten in ENIG bestand; geen achtergebleven scaffold-placeholders
        # behalve in templates/ — dat zijn de verifier-prompt-templates die hun
        # {{ANCHORS_PATH}}/{{SUITE_DIR}}/{{SKILL_ID}} pas op verify-tijd ingevuld krijgen.
        prompt_templates = (root / "templates").resolve()
        for f in sorted(root.rglob("*")):
            if not f.is_file():
                continue
            if f.name.endswith(".tmpl"):
                _fail(f"niet-gestript .tmpl-bestand: {f}")
            if prompt_templates in f.resolve().parents:
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if "{{" in text and "}}" in text:
                _fail(f"achtergebleven placeholder in {f}")
        _ok("pad-substitutie klopt, geen .tmpl/placeholder-restanten")

        # 3. alle .py parsen ----------------------------------------------------
        py_count = 0
        for py in sorted(root.rglob("*.py")):
            try:
                ast.parse(py.read_text(encoding="utf-8"))
            except SyntaxError as exc:
                _fail(f"{py} parse-fout: {exc}")
            py_count += 1
        _ok(f"alle {py_count} gegenereerde .py parsen schoon")

        # runtime-modules importeren -------------------------------------------
        sys.path.insert(0, str(root / "src"))
        for mod in (
            "skills",
            "skills.types",
            "skills.contract",
            "skills.anchors",
            "skills.runner",
            "skills.registry",
        ):
            importlib.import_module(mod)
        anchors = importlib.import_module("skills.anchors")
        runner = importlib.import_module("skills.runner")
        registry = importlib.import_module("skills.registry")
        _ok("runtime-modules importeren")

        # 4. anchors-validatie --------------------------------------------------
        clean_code = {
            "schema": "anchors/v1",
            "oracle_type": "code",
            "anchors": [
                {
                    "id": "x",
                    "type": "invariant",
                    "claim": "c",
                    "assertion": "abs(a - b) <= 1e-6",
                    "bindings": {"a": "skill_output", "b": "sandbox"},
                    "sources": ["s"],
                    "confidence": 0.9,
                }
            ],
        }
        errs = anchors.validate_mapping(clean_code)
        if errs:
            _fail(f"schone code-anchors afgewezen: {errs}")

        clean_agentic = {
            "schema": "anchors/v1",
            "oracle_type": "agentic",
            "anchors": [
                {
                    "id": "y",
                    "type": "must_include",
                    "claim": "c",
                    "detector": {"kind": "required_present", "pattern": "foo"},
                    "sources": ["s"],
                    "confidence": 0.9,
                }
            ],
        }
        errs = anchors.validate_mapping(clean_agentic)
        if errs:
            _fail(f"schone agentic-anchors afgewezen: {errs}")

        bad = {
            "schema": "x",
            "oracle_type": "code",
            "anchors": [{"id": "Bad ID", "confidence": True}],
        }
        if not anchors.validate_mapping(bad):
            _fail("misvormde anchors ten onrechte geaccepteerd")
        _ok("anchors.validate_mapping: schoon geaccepteerd, misvormd afgewezen")

        if importlib.util.find_spec("yaml"):
            for name in ("demo_code", "demo_agentic"):
                data = anchors.load_mapping(str(root / f"skills-library/anchors/{name}.yaml"))
                gen_errs = anchors.validate_mapping(data)
                if gen_errs:
                    _fail(f"gegenereerde anchors {name} afgewezen: {gen_errs}")
            _ok("gegenereerde anchors-files valideren schoon (PyYAML)")
        else:
            _skip("PyYAML afwezig — gegenereerde anchors niet file-gevalideerd")

        # 5. runner leak-scan ---------------------------------------------------
        leaky = "import os\n\ndef test_x():\n    open('/etc/passwd')\n"
        if not runner.validate_suite_source(leaky):
            _fail("lekkende suite ten onrechte geaccepteerd")
        clean = (
            "import math\n"
            "from skills.types import Result\n\n"
            "def test_ok(skill):\n"
            "    assert skill.run(1.0).score == 1.0\n"
        )
        errs = runner.validate_suite_source(clean)
        if errs:
            _fail(f"schone suite afgewezen: {errs}")
        _ok("runner.validate_suite_source: lek afgewezen, schoon geaccepteerd")

        # 6. registry contract-check -------------------------------------------
        import types as _types

        good = _types.SimpleNamespace(SKILL_ID="demo_code", SKILL_VERSION=1, run=lambda p: None)
        if registry.check_contract(good):
            _fail("goed module faalt contract-check")
        if not registry.check_contract(_types.SimpleNamespace()):
            _fail("slecht module passeert contract-check")
        _ok("registry.check_contract: goed ok, slecht afgewezen")

        # 7. end-to-end pytest-smoke (optioneel) -------------------------------
        if importlib.util.find_spec("pytest") and importlib.util.find_spec("yaml"):
            suite = root / "skills-library/test-suites/demo_code/v1"
            (suite / "test_smoke.py").write_text(
                "def test_smoke(skill):\n"
                "    assert skill.SKILL_ID == 'demo_code'\n"
                "    assert abs(skill.run(2.0).score - 2.0) <= 1e-6\n",
                encoding="utf-8",
            )
            env = dict(os.environ)
            env.update(
                {
                    "SKILL_ID": "demo_code",
                    "SKILL_VERSION": "1",
                    "SKILL_ALLOW_DRAFT": "1",
                    "SKILLS_LIBRARY_ROOT": str(root / "skills-library"),
                    "PYTHONDONTWRITEBYTECODE": "1",
                }
            )
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", str(suite), "-q", "-p", "no:cacheprovider"],
                env=env,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                _fail("end-to-end pytest-smoke faalde:\n" + proc.stdout + proc.stderr)
            _ok("end-to-end pytest-smoke groen (registry+conftest+skill samen)")
        else:
            _skip("pytest/PyYAML afwezig — end-to-end smoke overgeslagen")

        print("\nPASS: scaffold-selftest groen")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
