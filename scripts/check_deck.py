#!/usr/bin/env python3
"""Inspect common HTML slide conventions and asset references without executing JavaScript."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit


CSS_ASSET = re.compile(
    r"""url\(\s*["']?([^"')\s]+)|@import\s+["']([^"']+)""",
    re.IGNORECASE,
)
SOURCE_ATTRIBUTES = {
    "audio": ("src",),
    "embed": ("src",),
    "iframe": ("src",),
    "img": ("src",),
    "input": ("src",),
    "link": ("href",),
    "object": ("data",),
    "script": ("src",),
    "source": ("src",),
    "track": ("src",),
    "use": ("href", "xlink:href"),
    "video": ("src", "poster"),
}
EDIT_IDS = {
    "cover-edit-btn", "header-edit-btn", "save-html-btn", "edit-panel",
}


class DeckParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slide_count = 0
        self.canvas_count = 0
        self.saved = False
        self.editable_elements = 0
        self.edit_controls = 0
        self.embedded_images = 0
        self.assets = set()
        self.inside_style = False

    def record_asset(self, url, kind):
        url = url.strip()
        if not url or url.startswith("#") or url.lower().startswith("data:"):
            return
        parts = urlsplit(url)
        if parts.hostname:
            location = parts.hostname
        else:
            location = Path(parts.path).name or parts.scheme or "relative asset"
        self.assets.add((kind, location))

    def inspect_css(self, css):
        for match in CSS_ASSET.finditer(css):
            self.record_asset(match.group(1) or match.group(2), "CSS")

    def handle_starttag(self, tag, raw_attrs):
        attrs = {name: value or "" for name, value in raw_attrs}
        if tag == "html":
            self.saved = attrs.get("data-saved") == "true"
        if tag in {"section", "article", "div", "li"} and "slide" in attrs.get("class", "").split():
            self.slide_count += 1
        if tag == "canvas":
            self.canvas_count += 1
        if tag == "img" and attrs.get("src", "").lower().startswith("data:image/"):
            self.embedded_images += 1
        if "contenteditable" in attrs and attrs["contenteditable"].lower() != "false":
            self.editable_elements += 1
        if "data-edit-ui" in attrs or attrs.get("id") in EDIT_IDS:
            self.edit_controls += 1
        for name in SOURCE_ATTRIBUTES.get(tag, ()):
            self.record_asset(attrs.get(name, ""), attrs.get("rel") or tag)
        if attrs.get("style"):
            self.inspect_css(attrs["style"])
        if tag == "style":
            self.inside_style = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "style":
            self.inside_style = False

    def handle_data(self, data):
        if self.inside_style:
            self.inspect_css(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--slides", type=int, help="expected number of elements with the slide class")
    cli.add_argument("--offline", action="store_true", help="fail if common script, font, image or stylesheet references lead to a separate file or network resource")
    cli.add_argument("--presentation", action="store_true", help="require the template's saved marker and absence of inline editing controls")
    args = cli.parse_args()

    if args.slides is not None and args.slides < 1:
        cli.error("--slides must be positive")

    try:
        source = args.file.read_text(encoding="utf-8-sig")
        deck = DeckParser()
        deck.feed(source)
        deck.close()
    except (OSError, UnicodeError, ValueError) as error:
        cli.exit(2, f"Could not inspect {args.file.name} ({error})\n")

    print(
        f"{args.file.name}  slides={deck.slide_count}  canvases={deck.canvas_count}"
        f"  embedded_images={deck.embedded_images}  saved={str(deck.saved).lower()}"
        f"  edit_controls={deck.edit_controls}  editable_elements={deck.editable_elements}"
    )
    for kind, location in sorted(deck.assets):
        print(f"Asset reference  {kind}  {location}")

    failures = []
    if not deck.slide_count:
        failures.append("No slide elements found.")
    elif args.slides is not None and deck.slide_count != args.slides:
        failures.append(f"Expected {args.slides} slides.")
    if args.offline and deck.assets:
        failures.append("The file declares separate assets or network connections.")
    if args.presentation and (not deck.saved or deck.editable_elements or deck.edit_controls):
        failures.append("The presentation copy is missing the saved marker or still has editing controls.")
    for failure in failures:
        print(failure)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
