#!/usr/bin/env python3
"""Dependency-free accessibility and asset checks for the static game shell."""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class SiteParser(HTMLParser):
    def __init__(self, root: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.root = root
        self.errors: list[str] = []
        self.lang = ""
        self.has_viewport = False
        self.title = ""
        self.in_title = False
        self.h1_count = 0
        self.in_h1 = False
        self.h1_text = ""
        self.ids: list[str] = []
        self.buttons: list[dict[str, str]] = []
        self.button_stack: list[int] = []
        self.canvases: list[dict[str, str]] = []
        self.local_refs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key.lower(): value or "" for key, value in attrs}
        element_id = attributes.get("id")
        if element_id:
            self.ids.append(element_id)

        if tag == "html":
            self.lang = attributes.get("lang", "").strip()

        if tag == "meta" and attributes.get("name", "").lower() == "viewport":
            self.has_viewport = bool(attributes.get("content", "").strip())

        if tag == "title":
            self.in_title = True

        if tag == "h1":
            self.h1_count += 1
            self.in_h1 = True

        if tag == "button":
            self.buttons.append(
                {
                    "text": "",
                    "aria_label": attributes.get("aria-label", "").strip(),
                    "title": attributes.get("title", "").strip(),
                }
            )
            self.button_stack.append(len(self.buttons) - 1)

        if tag == "canvas":
            self.canvases.append(
                {
                    "role": attributes.get("role", "").lower(),
                    "aria_label": attributes.get("aria-label", "").strip(),
                    "aria_labelledby": attributes.get("aria-labelledby", "").strip(),
                }
            )

        if tag == "img" and "alt" not in attributes:
            self.errors.append("img element is missing its alt attribute")

        if tag == "iframe" and not (
            attributes.get("title", "").strip()
            or attributes.get("aria-label", "").strip()
        ):
            self.errors.append("iframe element is missing an accessible title")

        if tag == "script":
            self._record_local_reference(attributes.get("src", ""))
        elif tag == "link":
            self._record_local_reference(attributes.get("href", ""))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False
        elif tag == "button" and self.button_stack:
            self.button_stack.pop()

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self.in_h1:
            self.h1_text += data
        for index in self.button_stack:
            self.buttons[index]["text"] += data

    def _record_local_reference(self, reference: str) -> None:
        if not reference:
            return
        parsed = urlsplit(reference)
        if parsed.scheme or parsed.netloc or not parsed.path:
            return
        self.local_refs.append(parsed.path)

    def finish(self) -> list[str]:
        if not self.lang:
            self.errors.append("html element must declare a language")
        if not self.has_viewport:
            self.errors.append("a non-empty viewport meta tag is required")
        if not self.title.strip():
            self.errors.append("document title must not be empty")
        if self.h1_count != 1 or not self.h1_text.strip():
            self.errors.append("document must contain exactly one non-empty h1")

        duplicates = sorted({value for value in self.ids if self.ids.count(value) > 1})
        if duplicates:
            self.errors.append("duplicate id attributes: " + ", ".join(duplicates))

        for index, button in enumerate(self.buttons, start=1):
            if not (button["aria_label"] or button["title"] or button["text"].strip()):
                self.errors.append(f"button {index} has no accessible name")

        for index, canvas in enumerate(self.canvases, start=1):
            if canvas["role"] != "img" or not (
                canvas["aria_label"] or canvas["aria_labelledby"]
            ):
                self.errors.append(f"canvas {index} needs role=img and an accessible name")

        for reference in self.local_refs:
            target = (self.root / reference).resolve()
            if not target.is_file():
                self.errors.append(f"local asset does not exist: {reference}")

        return self.errors


def audit_html(source: str, root: Path) -> list[str]:
    parser = SiteParser(root)
    parser.feed(source)
    parser.close()
    return parser.finish()


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    page = root / "index.html"
    try:
        source = page.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: cannot read {page.name}: {exc}")
        return 1

    errors = audit_html(source, root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("Static HTML quality checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
