from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from backend.configuration import (
    environment_variable_status,
    load_backend_environment,
)


class BackendConfigurationTests(unittest.TestCase):
    def test_dotenv_is_loaded_from_project_root_not_current_directory(self):
        names = ("IVYAI_API_KEY", "GEMINI_API_KEY")
        previous = {name: os.environ.pop(name, None) for name in names}
        original_directory = Path.cwd()
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / ".env").write_text(
                    "IVYAI_API_KEY=fixture-ivy\nGEMINI_API_KEY=\n",
                    encoding="utf-8",
                )
                elsewhere = root / "elsewhere"
                elsewhere.mkdir()
                try:
                    os.chdir(elsewhere)
                    loaded_path = load_backend_environment(root)
                finally:
                    os.chdir(original_directory)

                self.assertEqual(loaded_path, root / ".env")
                self.assertEqual(os.environ.get("IVYAI_API_KEY"), "fixture-ivy")
                self.assertEqual(os.environ.get("GEMINI_API_KEY"), "")
        finally:
            os.chdir(original_directory)
            for name in names:
                os.environ.pop(name, None)
                if previous[name] is not None:
                    os.environ[name] = previous[name]

    def test_process_environment_takes_precedence_over_dotenv(self):
        previous = os.environ.get("IVYAI_API_KEY")
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / ".env").write_text(
                    "IVYAI_API_KEY=file-value\n",
                    encoding="utf-8",
                )
                os.environ["IVYAI_API_KEY"] = "process-value"

                load_backend_environment(root)

                self.assertEqual(os.environ["IVYAI_API_KEY"], "process-value")
        finally:
            os.environ.pop("IVYAI_API_KEY", None)
            if previous is not None:
                os.environ["IVYAI_API_KEY"] = previous

    def test_missing_empty_and_misnamed_provider_variables_are_distinguished(self):
        names = ("IVYAI_API_KEY", "GEMINI_API_KEY", "GEMINI_KEY")
        previous = {name: os.environ.pop(name, None) for name in names}
        try:
            os.environ["IVYAI_API_KEY"] = "configured"
            os.environ["GEMINI_API_KEY"] = " "
            os.environ["GEMINI_KEY"] = "configured"

            self.assertEqual(environment_variable_status("IVYAI_API_KEY"), "present")
            self.assertEqual(environment_variable_status("GEMINI_API_KEY"), "empty")
            self.assertEqual(environment_variable_status("GEMINI_API_KEY"), "empty")
            os.environ.pop("GEMINI_API_KEY")
            self.assertEqual(environment_variable_status("GEMINI_API_KEY"), "missing")
        finally:
            for name in names:
                os.environ.pop(name, None)
                if previous[name] is not None:
                    os.environ[name] = previous[name]


if __name__ == "__main__":
    unittest.main()
