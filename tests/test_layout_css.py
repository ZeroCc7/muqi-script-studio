from __future__ import annotations

import re
import unittest
from pathlib import Path


CSS = Path("styles.css").read_text(encoding="utf-8")


def css_block(selector: str) -> str:
    match = re.search(rf"{re.escape(selector)}\s*\{{(?P<body>.*?)\n\}}", CSS, re.S)
    if not match:
        raise AssertionError(f"Missing CSS block: {selector}")
    return match.group("body")


class LayoutCssTests(unittest.TestCase):
    def test_planning_layout_uses_remaining_height_instead_of_content_h(self):
        block = css_block(".planning-layout")

        self.assertIn("flex: 1", block)
        self.assertIn("min-height: 0", block)

    def test_episode_columns_fill_parent_instead_of_viewport_formula(self):
        for selector in [".episode-list", ".ep-right"]:
            block = css_block(selector)
            self.assertNotIn("height: var(--content-h)", block)
            self.assertIn("height: 100%", block)
            self.assertIn("min-height: 0", block)

    def test_script_editors_can_shrink_inside_viewport(self):
        for selector in [".script-writing-panel", ".writing-layout", ".script-editor-textarea", ".editable"]:
            block = css_block(selector)
            self.assertIn("min-height: 0", block)


if __name__ == "__main__":
    unittest.main()
