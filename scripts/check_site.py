#!/usr/bin/env python3
"""Check deployable files and consistent public company metadata with stdlib only."""
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import unittest
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []
        self.json_text = []
        self.in_json = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == "script":
            self.in_json = attrs.get("type") == "application/ld+json"

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json = False

    def handle_data(self, data):
        (self.json_text if self.in_json else self.text).append(data)


class SiteChecks(unittest.TestCase):
    def setUp(self):
        self.page = Document((ROOT / "index.html").read_text())
        self.organisation = json.loads("".join(self.page.json_text))

    def test_corporate_identity_is_consistent(self):
        value = self.organisation
        visible = " ".join(" ".join(self.page.text).split())
        self.assertEqual(value["@type"], "Organization")
        self.assertEqual(value["legalName"], "Curiosity Stack Ltd")
        self.assertIsInstance(value["duns"], str)
        self.assertEqual(value["duns"], "234383212")
        self.assertEqual(value["identifier"]["value"], "16878568")
        self.assertIn("Companies House", value["identifier"]["propertyID"])
        self.assertEqual(value["foundingDate"], "2025-11-27")
        for text in (value["legalName"], value["duns"], value["identifier"]["value"],
                     value["address"]["streetAddress"], value["address"]["postalCode"],
                     "England and Wales", "27 November 2025"):
            self.assertIn(text, visible)
        self.assertEqual(value["email"], "hello@curiositystack.dev")
        self.assertIn(value["email"], visible)
        self.assertTrue(any(tag == "a" and attrs.get("href") == "mailto:" + value["email"]
                            for tag, attrs in self.page.tags))

    def test_canonical_and_discovery_files_agree(self):
        url = "https://curiositystack.dev/"
        self.assertEqual(self.organisation["url"], url)
        canonical = [attrs["href"] for tag, attrs in self.page.tags
                     if tag == "link" and attrs.get("rel") == "canonical"]
        self.assertEqual(canonical, [url])
        og_url = [attrs["content"] for tag, attrs in self.page.tags
                  if tag == "meta" and attrs.get("property") == "og:url"]
        self.assertEqual(og_url, [url])
        sitemap = ET.parse(ROOT / "sitemap.xml")
        locations = [element.text for element in sitemap.findall(".//{*}loc")]
        self.assertEqual(locations, [url])
        self.assertIn("Sitemap: " + url + "sitemap.xml", (ROOT / "robots.txt").read_text())
        self.assertEqual((ROOT / "CNAME").read_text().splitlines(), ["curiositystack.dev"])
        self.assertEqual((ROOT / ".nojekyll").stat().st_size, 0)

    def test_local_links_resolve_without_origin_root_assumptions(self):
        ids = [attrs["id"] for _, attrs in self.page.tags if "id" in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        for _, attrs in self.page.tags:
            for attribute in ("src", "href"):
                target = attrs.get(attribute, "")
                if not target:
                    continue
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                self.assertFalse(parsed.path.startswith("/"), target)
                if parsed.path and parsed.path != "./":
                    path = (ROOT / unquote(parsed.path)).resolve()
                    self.assertTrue(path.is_relative_to(ROOT))
                    self.assertTrue(path.exists(), target)
                if parsed.fragment:
                    self.assertIn(parsed.fragment, ids)

    def test_semantic_structure_and_no_runtime_scripts(self):
        self.assertTrue(any(tag == "html" and attrs.get("lang") == "en-GB"
                            for tag, attrs in self.page.tags))
        for landmark in ("header", "main", "footer", "h1"):
            self.assertEqual(sum(tag == landmark for tag, _ in self.page.tags), 1)
        self.assertFalse(any(tag in ("form", "iframe", "input") for tag, _ in self.page.tags))
        for tag, attrs in self.page.tags:
            self.assertFalse(any(name.lower().startswith("on") for name in attrs))
            if tag == "script":
                self.assertEqual(attrs.get("type"), "application/ld+json")
                self.assertNotIn("src", attrs)
            if "tabindex" in attrs:
                self.assertLessEqual(int(attrs["tabindex"]), 0)
        self.assertIn("prefers-color-scheme: dark", (ROOT / "styles.css").read_text())
        self.assertIn(":focus-visible", (ROOT / "styles.css").read_text())

    def test_social_image_and_svg_assets(self):
        image = (ROOT / "assets/social-card.png").read_bytes()
        self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", image[16:24]), (1200, 630))
        for path in (ROOT / "assets").glob("*.svg"):
            self.assertEqual(ET.parse(path).getroot().tag, "{http://www.w3.org/2000/svg}svg")
        meta = dict((attrs.get("property"), attrs.get("content"))
                    for tag, attrs in self.page.tags if tag == "meta")
        self.assertEqual(meta["og:image"], "https://curiositystack.dev/assets/social-card.png")

    def test_error_page_is_self_contained_and_not_indexed(self):
        error = Document((ROOT / "404.html").read_text())
        self.assertTrue(any(tag == "meta" and attrs.get("name") == "robots"
                            and "noindex" in attrs.get("content", "")
                            for tag, attrs in error.tags))
        self.assertFalse(any(tag in ("script", "iframe") or
                             (tag == "link" and attrs.get("rel") == "stylesheet")
                             for tag, attrs in error.tags))
        self.assertTrue(any(tag == "a" and attrs.get("href") == self.organisation["url"]
                            for tag, attrs in error.tags))


if __name__ == "__main__":
    unittest.main(verbosity=2)
