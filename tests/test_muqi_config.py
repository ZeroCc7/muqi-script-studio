from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

import muqi_config


class MuqiConfigTests(unittest.TestCase):
    def test_user_env_path_uses_appdata_on_windows(self):
        env = {"APPDATA": r"C:\Users\zero\AppData\Roaming"}

        path = muqi_config.user_env_path(platform_name="win32", env=env)

        self.assertEqual(
            path,
            Path(r"C:\Users\zero\AppData\Roaming") / "Muqi Script Studio" / ".env",
        )

    def test_user_env_path_uses_application_support_on_macos(self):
        env = {"HOME": "/Users/zero"}

        path = muqi_config.user_env_path(platform_name="darwin", env=env)

        self.assertEqual(
            path,
            Path("/Users/zero/Library/Application Support/Muqi Script Studio/.env"),
        )

    def test_parse_env_keeps_only_supported_keys_and_ignores_comments(self):
        text = """
        # comment
        OPENAI_API_KEY=sk-test
        UNKNOWN=value
        OPENAI_BASE_URL="https://api.example.test/v1"
        DATABASE_URL=
        """

        parsed = muqi_config.parse_env_text(text)

        self.assertEqual(parsed["OPENAI_API_KEY"], "sk-test")
        self.assertEqual(parsed["OPENAI_BASE_URL"], "https://api.example.test/v1")
        self.assertEqual(parsed["DATABASE_URL"], "")
        self.assertNotIn("UNKNOWN", parsed)

    def test_write_user_env_preserves_supported_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / ".env"

            muqi_config.write_user_env(
                {
                    "OPENAI_MODEL_ID": "gpt-4o",
                    "OPENAI_API_KEY": "sk-test",
                    "ATTACHMENT_STORAGE": "local",
                },
                target,
            )

            self.assertEqual(
                target.read_text(encoding="utf-8"),
                "OPENAI_API_KEY=sk-test\n"
                "OPENAI_MODEL_ID=gpt-4o\n"
                "ATTACHMENT_STORAGE=local\n",
            )

    def test_mask_secret_keeps_short_tail(self):
        self.assertEqual(muqi_config.mask_secret("sk-1234567890"), "sk-1******7890")
        self.assertEqual(muqi_config.mask_secret(""), "")

    def test_load_app_env_allows_user_env_to_override_project_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_env = root / ".env"
            user_env = root / "user.env"
            project_env.write_text(
                "OPENAI_API_KEY=project-key\nOPENAI_MODEL_ID=project-model\n",
                encoding="utf-8",
            )
            user_env.write_text(
                "OPENAI_API_KEY=user-key\nOPENAI_BASE_URL=https://api.example.test/v1\n",
                encoding="utf-8",
            )
            target_env = {}

            muqi_config.load_app_env(project_env=project_env, user_env=user_env, env=target_env)

            self.assertEqual(target_env["OPENAI_API_KEY"], "user-key")
            self.assertEqual(target_env["OPENAI_MODEL_ID"], "project-model")
            self.assertEqual(target_env["OPENAI_BASE_URL"], "https://api.example.test/v1")


if __name__ == "__main__":
    unittest.main()
