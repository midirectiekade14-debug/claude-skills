#!/usr/bin/env python3
"""selftest.py — regression check for the scaffold generator.

Generates BOTH skill types into a disposable temp dir and proves:
  1. init-pipeline + new-skill (code, agentic) run without error.
  2. Path substitution is correct (__id__ → skill_id, .tmpl stripped) and the expected
     files exist; no leftover {{...}} placeholders anywhere.
  3. All generated .py files parse cleanly (ast.parse).
  4. skills.anchors.validate_mapping: clean code and agentic anchors accepted,
     malformed anchors rejected; generated anchors files validate cleanly (PyYAML).
  5. skills.runner.validate_suite_source: leaking suite rejected, clean one accepted.
  6. skills.registry.check_contract: good module ok, bad module rejected.
  7. (optional) end-to-end pytest smoke test (requires pytest + PyYAML): the generated
     registry + conftest + skill.py load and run together.

Exit code 0 = green. Run: python selftest.py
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
sys.path.insert(0, str(HERE))  # so that 'import scaffold' works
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

        # 1. generation ----------------------------------------------------------
        scaffold.init_pipeline(root, project_name="selftest_proj", date="2026-06-13")
        scaffold.new_skill(root, skill_id="demo_code", oracle_type="code", date="2026-06-13")
        scaffold.new_skill(root, skill_id="demo_agentic", oracle_type="agentic", date="2026-06-13")
        _ok("init-pipeline + new-skill (code, agentic) generated")

        # 2. path substitution + expected files ------------------------------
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
            _fail("missing files:\n  " + "\n  ".join(missing))
        if (root / "skills-library/skills/__id__").exists():
            _fail("__id__ not substituted in path")
        # no leftover .tmpl files in ANY file; no leftover scaffold placeholders
        # except in templates/ — those are the verifier prompt templates whose
        # {{ANCHORS_PATH}}/{{SUITE_DIR}}/{{SKILL_ID}} only get filled in at verify time.
        prompt_templates = (root / "templates").resolve()
        for f in sorted(root.rglob("*")):
            if not f.is_file():
                continue
            if f.name.endswith(".tmpl"):
                _fail(f"unstripped .tmpl file: {f}")
            if prompt_templates in f.resolve().parents:
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if "{{" in text and "}}" in text:
                _fail(f"leftover placeholder in {f}")
        _ok("path substitution correct, no .tmpl/placeholder leftovers")

        # 3. parse all .py files ----------------------------------------------------
        py_count = 0
        for py in sorted(root.rglob("*.py")):
            try:
                ast.parse(py.read_text(encoding="utf-8"))
            except SyntaxError as exc:
                _fail(f"{py} parse error: {exc}")
            py_count += 1
        _ok(f"all {py_count} generated .py files parse cleanly")

        # import runtime modules -------------------------------------------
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
        _ok("import runtime modules")

        # 4. anchors validation --------------------------------------------------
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
            _fail(f"clean code anchors rejected: {errs}")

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
            _fail(f"clean agentic anchors rejected: {errs}")

        bad = {
            "schema": "x",
            "oracle_type": "code",
            "anchors": [{"id": "Bad ID", "confidence": True}],
        }
        if not anchors.validate_mapping(bad):
            _fail("malformed anchors incorrectly accepted")
        _ok("anchors.validate_mapping: clean accepted, malformed rejected")

        if importlib.util.find_spec("yaml"):
            for name in ("demo_code", "demo_agentic"):
                data = anchors.load_mapping(str(root / f"skills-library/anchors/{name}.yaml"))
                gen_errs = anchors.validate_mapping(data)
                if gen_errs:
                    _fail(f"generated anchors {name} rejected: {gen_errs}")
            _ok("generated anchors files validate cleanly (PyYAML)")
        else:
            _skip("PyYAML absent — generated anchors not file-validated")

        # 5. runner leak scan ---------------------------------------------------
        leaky = "import os\n\ndef test_x():\n    open('/etc/passwd')\n"
        if not runner.validate_suite_source(leaky):
            _fail("leaking suite incorrectly accepted")
        clean = (
            "import math\n"
            "from skills.types import Result\n\n"
            "def test_ok(skill):\n"
            "    assert skill.run(1.0).score == 1.0\n"
        )
        errs = runner.validate_suite_source(clean)
        if errs:
            _fail(f"clean suite rejected: {errs}")
        _ok("runner.validate_suite_source: leak rejected, clean accepted")

        # 6. registry contract check -------------------------------------------
        import types as _types

        good = _types.SimpleNamespace(SKILL_ID="demo_code", SKILL_VERSION=1, run=lambda p: None)
        if registry.check_contract(good):
            _fail("good module fails contract check")
        if not registry.check_contract(_types.SimpleNamespace()):
            _fail("bad module passes contract check")
        _ok("registry.check_contract: good ok, bad rejected")

        # 7. end-to-end pytest smoke test (optional) -------------------------------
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
                _fail("end-to-end pytest smoke test failed:\n" + proc.stdout + proc.stderr)
            _ok("end-to-end pytest smoke test green (registry+conftest+skill together)")
        else:
            _skip("pytest/PyYAML absent — end-to-end smoke test skipped")

        print("\nPASS: scaffold-selftest green")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
