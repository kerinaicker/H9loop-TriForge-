"""Automated unit tests for H9loop TriForge (offline, using fake model responses)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import agents
import config

FAKE_API_KEY = "AIzaFakeTestKey1234567890abcdef"


def _valid_plan_payload() -> dict[str, str]:
    return {
        "prd.md": (
            "# PRD\n\n## Goal\nHelp spaza owners track stock.\n\n"
            "## Users\nSpaza shop owners.\n\n## Problem\nStock runs out unnoticed.\n\n"
            "## Scope\nAdd items, record sales, show low stock.\n\n"
            "## Out of scope\nCloud sync and user login.\n"
        ),
        "user_stories.md": (
            "As a shop owner, I want to add stock items with a quantity, so that I know what I have. (F1)\n"
            "As a shop owner, I want to record a sale, so that stock decreases automatically. (F2)\n"
            "As a shop owner, I want to see items with fewer than 5 units, so that I can restock. (F3)\n"
            "As a shop owner, I want data saved locally, so that it works offline. (F4)\n"
            "As a shop owner, I want simple English labels, so that the app is easy to use. (F5)\n"
        ),
        "feature_priority.md": (
            "MUST | F1 | Add a stock item with a quantity.\n"
            "MUST | F2 | Record a sale that reduces stock quantity.\n"
            "MUST | F3 | Display stock items with fewer than five units remaining.\n"
            "SHOULD | F4 | Save stock locally in browser storage.\n"
            "COULD | F5 | Show total stock item count.\n"
        ),
        "architecture.md": (
            "Screens: Stock list, Add item, Record sale, Low stock.\n"
            "Technology: Plain HTML, CSS, and JavaScript.\n"
            "Data: Saved locally in browser localStorage.\n"
        ),
    }


def _valid_design_payload() -> dict[str, str]:
    return {
        "design_system.md": (
            "Primary: #1E3A8A\nAccent: #B91C1C\n"
            "Fonts: Plus Jakarta Sans, Georgia\nSpacing: 8px, 16px\nButtons: 44px height.\n"
        ),
        "screen_specs.md": (
            "# Screens\n- Add Item Screen covers F1\n"
            "- Sale Screen covers F2\n- Low Stock Alert covers F3\n"
        ),
        "prototype.html": (
            "<!doctype html><html><head><title>Proto</title></head>"
            "<body><button onclick=\"alert('ok')\">Test</button></body></html>"
        ),
        "accessibility.md": (
            "- Text contrast >= 4.5:1\n- Buttons at least 44px high\n"
            "- Labels for every input\n- Full keyboard accessibility\n"
        ),
    }


def _valid_build_plan_payload() -> dict[str, str]:
    return {
        "build_plan.md": (
            "# Build Plan\n"
            "- `index.html`: App layout and forms (F1, F2, F3)\n"
            "- `styles.css`: Mobile-first styles (F1, F2, F3)\n"
            "- `app.js`: Stock logic and localStorage persistence (F1, F2, F3)\n"
        )
    }


def _valid_build_app_payload() -> dict[str, str]:
    return {
        "index.html": (
            "<!doctype html><html><head><link rel='stylesheet' href='styles.css'></head>"
            "<body><!-- F1 F2 F3 --><div id='app'></div>"
            "<script src='app.js'></script></body></html>"
        ),
        "styles.css": "/* F1 F2 F3 */ body { font-family: sans-serif; }",
        "app.js": (
            "// F1: Add stock item\n// F2: Record sale\n// F3: Low stock list\n"
            "function save(d){ try { localStorage.setItem('s', JSON.stringify(d)); } catch(e){} }\n"
        ),
    }


class TestTriForge(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.output_root = Path(self.tmp.name) / "output"
        self.idea = "A spaza shop stock helper web app with local browser storage."

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_01_empty_idea_rejected(self) -> None:
        ok1, _ = agents.validate_idea("")
        ok2, _ = agents.validate_idea("   \n\t ")
        self.assertFalse(ok1)
        self.assertFalse(ok2)

    def test_02_long_idea_rejected(self) -> None:
        long_idea = "a" * (config.MAX_IDEA_CHARS + 1)
        ok, _ = agents.validate_idea(long_idea)
        self.assertFalse(ok)

    def test_03_unsafe_file_paths_rejected(self) -> None:
        for bad in ("/etc/passwd", "../secret.md", "sub/file.js", "C:\\temp.js", ".env"):
            ok, _ = agents.validate_safe_filename(bad)
            self.assertFalse(ok, f"Expected rejection for {bad}")

    def test_04_unsupported_file_extensions_rejected(self) -> None:
        for bad in ("script.py", "run.exe", "binary.bin", "Makefile"):
            ok, _ = agents.validate_safe_filename(bad)
            self.assertFalse(ok, f"Expected rejection for {bad}")

    def test_05_plan_fails_when_required_files_missing(self) -> None:
        incomplete = _valid_plan_payload()
        incomplete.pop("architecture.md")
        res = agents.validate_plan_files(incomplete)
        self.assertFalse(res.passed)

    def test_06_design_fails_when_must_feature_missing_in_screen_specs(self) -> None:
        design = _valid_design_payload()
        design["screen_specs.md"] = "Only covers F1 and F2."
        res = agents.validate_design_files(design, must_ids=["F1", "F2", "F3"])
        self.assertFalse(res.passed)
        self.assertTrue(any("F3" in msg for msg in res.failed_checks))

    def test_07_build_fails_when_required_application_file_missing(self) -> None:
        app_files = _valid_build_app_payload()
        app_files.pop("app.js")
        res = agents.validate_build_app_files(app_files, must_ids=["F1", "F2", "F3"])
        self.assertFalse(res.passed)
        self.assertTrue(any("app.js" in msg for msg in res.failed_checks))

    def test_08_done_only_assigned_after_all_checks_pass(self) -> None:
        project_dir = agents.create_unique_project_dir(self.idea, self.output_root)
        agents.save_run_record(project_dir, agents.init_run_record(project_dir.name))

        bad_plan = _valid_plan_payload()
        bad_plan["prd.md"] = "Missing required sections."

        calls = {"count": 0}

        def fake_model(_key: str, _prompt: str) -> str:
            calls["count"] += 1
            if calls["count"] == 1:
                return json.dumps(bad_plan)
            return json.dumps(_valid_plan_payload())

        res = agents.run_plan_stage(
            project_dir,
            self.idea,
            api_key=FAKE_API_KEY,
            model_fn=fake_model,
            output_root=self.output_root,
        )
        self.assertEqual(res["status"], config.STAGE_DONE)
        rec = agents.load_run_record(project_dir)
        self.assertEqual(rec["plan"], config.STAGE_DONE)
        self.assertEqual(rec["attempts_used"]["plan"], 2)

    def test_09_generation_stops_after_two_unsuccessful_attempts(self) -> None:
        project_dir = agents.create_unique_project_dir(self.idea, self.output_root)
        agents.save_run_record(project_dir, agents.init_run_record(project_dir.name))

        bad_plan = _valid_plan_payload()
        bad_plan["prd.md"] = "Invalid PRD"
        calls = {"count": 0}

        def always_bad(_key: str, _prompt: str) -> str:
            calls["count"] += 1
            return json.dumps(bad_plan)

        res = agents.run_plan_stage(
            project_dir,
            self.idea,
            api_key=FAKE_API_KEY,
            model_fn=always_bad,
            output_root=self.output_root,
        )
        self.assertEqual(calls["count"], config.MAX_ATTEMPTS)
        self.assertEqual(res["status"], config.STAGE_NEEDS_HUMAN)
        rec = agents.load_run_record(project_dir)
        self.assertEqual(rec["plan"], config.STAGE_NEEDS_HUMAN)
        self.assertEqual(rec["status"], config.STATUS_NEEDS_HUMAN)

    def test_10_design_locked_until_plan_approved(self) -> None:
        project_dir = agents.create_unique_project_dir(self.idea, self.output_root)
        agents.save_run_record(project_dir, agents.init_run_record(project_dir.name))
        agents.run_plan_stage(
            project_dir,
            self.idea,
            api_key=FAKE_API_KEY,
            model_fn=lambda _k, _p: json.dumps(_valid_plan_payload()),
            output_root=self.output_root,
        )
        with self.assertRaises(agents.TriForgeError):
            agents.run_design_stage(
                project_dir,
                api_key=FAKE_API_KEY,
                model_fn=lambda _k, _p: json.dumps(_valid_design_payload()),
                output_root=self.output_root,
            )
        self.assertEqual(list((project_dir / config.DESIGN_DIR_NAME).iterdir()), [])

    def test_11_build_locked_until_design_approved(self) -> None:
        project_dir = agents.create_unique_project_dir(self.idea, self.output_root)
        agents.save_run_record(project_dir, agents.init_run_record(project_dir.name))
        agents.run_plan_stage(
            project_dir,
            self.idea,
            api_key=FAKE_API_KEY,
            model_fn=lambda _k, _p: json.dumps(_valid_plan_payload()),
            output_root=self.output_root,
        )
        agents.approve_plan(project_dir)
        agents.run_design_stage(
            project_dir,
            api_key=FAKE_API_KEY,
            model_fn=lambda _k, _p: json.dumps(_valid_design_payload()),
            output_root=self.output_root,
        )
        with self.assertRaises(agents.TriForgeError):
            agents.run_build_plan_stage(
                project_dir,
                api_key=FAKE_API_KEY,
                model_fn=lambda _k, _p: json.dumps(_valid_build_plan_payload()),
                output_root=self.output_root,
            )
        self.assertEqual(list((project_dir / config.BUILD_DIR_NAME).iterdir()), [])

    def test_12_no_app_code_written_before_build_plan_approval(self) -> None:
        project_dir = agents.create_unique_project_dir(self.idea, self.output_root)
        agents.save_run_record(project_dir, agents.init_run_record(project_dir.name))
        agents.run_plan_stage(
            project_dir,
            self.idea,
            api_key=FAKE_API_KEY,
            model_fn=lambda _k, _p: json.dumps(_valid_plan_payload()),
            output_root=self.output_root,
        )
        agents.approve_plan(project_dir)
        agents.run_design_stage(
            project_dir,
            api_key=FAKE_API_KEY,
            model_fn=lambda _k, _p: json.dumps(_valid_design_payload()),
            output_root=self.output_root,
        )
        agents.approve_design(project_dir)
        agents.run_build_plan_stage(
            project_dir,
            api_key=FAKE_API_KEY,
            model_fn=lambda _k, _p: json.dumps(_valid_build_plan_payload()),
            output_root=self.output_root,
        )
        build_contents = [p.name for p in (project_dir / config.BUILD_DIR_NAME).iterdir()]
        self.assertEqual(build_contents, [config.BUILD_PLAN_FILE])
        with self.assertRaises(agents.TriForgeError):
            agents.run_build_code_stage(
                project_dir,
                api_key=FAKE_API_KEY,
                model_fn=lambda _k, _p: json.dumps(_valid_build_app_payload()),
                output_root=self.output_root,
            )

    def test_13_existing_project_files_not_overwritten(self) -> None:
        p1 = agents.create_unique_project_dir(self.idea, self.output_root)
        p2 = agents.create_unique_project_dir(self.idea, self.output_root)
        self.assertNotEqual(p1, p2)

        stage_dir = p1 / config.PLAN_DIR_NAME
        (stage_dir / "prd.md").write_text("existing", encoding="utf-8")
        with self.assertRaises(agents.TriForgeError):
            agents.write_stage_files_no_overwrite(
                stage_dir, {"prd.md": "new content"}, output_root=self.output_root
            )
        self.assertEqual((stage_dir / "prd.md").read_text(encoding="utf-8"), "existing")

    def test_14_api_keys_not_embedded_in_output_files(self) -> None:
        leaked_plan = _valid_plan_payload()
        leaked_plan["prd.md"] += f"\nSecret: {FAKE_API_KEY}\n"
        res = agents.validate_plan_files(leaked_plan, api_key=FAKE_API_KEY)
        self.assertFalse(res.passed)
        self.assertTrue(any("Secret/API key" in msg for msg in res.failed_checks))


if __name__ == "__main__":
    unittest.main()
