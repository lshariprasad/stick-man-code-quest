"""Tests for the static game's HTML quality audit."""

from pathlib import Path
import unittest

from scripts.check_site import audit_html


ROOT = Path(__file__).resolve().parents[1]


class SiteQualityTests(unittest.TestCase):
    def test_current_game_page_passes_the_audit(self) -> None:
        page = ROOT / "index.html"
        errors = audit_html(page.read_text(encoding="utf-8"), ROOT)
        self.assertEqual(errors, [])

    def test_missing_language_and_viewport_are_reported(self) -> None:
        html = "<html><head><title>Game</title></head><body><h1>Game</h1></body></html>"
        errors = audit_html(html, ROOT)
        self.assertTrue(any("declare a language" in error for error in errors))
        self.assertTrue(any("viewport meta tag" in error for error in errors))

    def test_unnamed_button_and_canvas_are_reported(self) -> None:
        html = (
            '<html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Game</title></head><body><h1>Game</h1>"
            "<button></button><canvas></canvas></body></html>"
        )
        errors = audit_html(html, ROOT)
        self.assertTrue(any("button 1 has no accessible name" in error for error in errors))
        self.assertTrue(any("canvas 1 needs role=img" in error for error in errors))

    def test_duplicate_ids_and_missing_image_alt_are_reported(self) -> None:
        html = (
            '<html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Game</title></head><body><h1>Game</h1>"
            '<div id="same"></div><div id="same"></div><img src="missing.png">'
            "</body></html>"
        )
        errors = audit_html(html, ROOT)
        self.assertTrue(any("duplicate id attributes" in error for error in errors))
        self.assertTrue(any("missing its alt attribute" in error for error in errors))

    def test_missing_local_script_is_reported(self) -> None:
        html = (
            '<html lang="en"><head><meta name="viewport" content="width=device-width">'
            '<title>Game</title><script src="missing.js"></script></head>'
            "<body><h1>Game</h1></body></html>"
        )
        errors = audit_html(html, ROOT)
        self.assertTrue(any("local asset does not exist: missing.js" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
