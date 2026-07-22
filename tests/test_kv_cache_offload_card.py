from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ElementTree


REPO_ROOT = Path(__file__).resolve().parents[1]
INDEX_HTML = REPO_ROOT / "index.html"

ENGLISH_TITLE = "KV-Cache Offload to CXL Memory"
ENGLISH_DESC = (
    "Keep active KV blocks in GPU HBM and move colder blocks to scalable CXL "
    "memory. The RISC-V RPU directs placement, eviction, and prefetch while "
    "descriptor-driven DMA moves data between tiers."
)


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def normalized_i18n_text(fragment, key):
    pattern = (
        r"<(?P<tag>[A-Za-z][\w:-]*)\b[^>]*\bdata-i18n=[\"']%s[\"'][^>]*>"
        r"(?P<body>.*?)</(?P=tag)\s*>" % re.escape(key)
    )
    match = re.search(pattern, fragment, re.DOTALL)
    if match is None:
        return None
    return " ".join(re.sub(r"<[^>]+>", " ", match.group("body")).split())


class KVCacheOffloadCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX_HTML.read_text(encoding="utf-8")
        start = cls.html.find("<!-- KV-Cache CXL Offload -->")
        end = cls.html.find("<!-- CXL/LPU Expansion -->", start)
        cls.card = cls.html[start:end] if start >= 0 and end > start else ""

    def parsed_card(self):
        self.assertTrue(self.card, "KV-cache offload card is missing")
        match = re.search(r"(<div\b.*</div>)\s*$", self.card, re.DOTALL)
        self.assertIsNotNone(match, "offload card wrapper is missing")
        try:
            return ElementTree.fromstring(match.group(1))
        except ElementTree.ParseError as error:
            self.fail("offload card is not well-formed XML-compatible HTML: %s" % error)

    def test_first_card_has_approved_copy_and_badges(self):
        root = self.parsed_card()
        self.assertEqual(
            ENGLISH_TITLE,
            normalized_i18n_text(self.card, "products.computeTitle"),
        )
        self.assertEqual(
            ENGLISH_DESC,
            normalized_i18n_text(self.card, "products.computeDesc"),
        )
        self.assertNotIn("RISCV + XPU Compute Platform", self.card)

        badges = [
            " ".join((span.text or "").split())
            for span in root.iter()
            if local_name(span.tag) == "span" and span.get("data-i18n") is None
        ]
        self.assertEqual(["GPU HBM", "RPU + DMA", "CXL Memory"], badges)

    def test_icon_is_decorative_and_encodes_bidirectional_tiering(self):
        root = self.parsed_card()
        svgs = [element for element in root.iter() if local_name(element.tag) == "svg"]
        self.assertEqual(1, len(svgs))
        svg = svgs[0]
        self.assertEqual("80", svg.get("width"))
        self.assertEqual("80", svg.get("height"))
        self.assertEqual("0 0 100 100", svg.get("viewBox"))
        self.assertEqual("true", svg.get("aria-hidden"))
        self.assertEqual("false", svg.get("focusable"))

        tiers = {
            element.get("data-tier")
            for element in svg.iter()
            if element.get("data-tier")
        }
        controllers = {
            element.get("data-controller")
            for element in svg.iter()
            if element.get("data-controller")
        }
        flows = [
            element
            for element in svg.iter()
            if element.get("data-flow") is not None
        ]
        self.assertEqual({"gpu-hbm", "cxl-memory"}, tiers)
        self.assertEqual({"rpu-dma"}, controllers)
        self.assertCountEqual(
            [element.get("data-flow") for element in flows],
            ["offload", "prefetch"],
        )
        self.assertTrue(all(element.get("marker-end") for element in flows))

        ids = [element.get("id") for element in svg.iter() if element.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(value.startswith("kv-card-") for value in ids))
        marker_ids = {
            element.get("id")
            for element in svg.iter()
            if local_name(element.tag) == "marker"
        }
        for flow in flows:
            marker = re.fullmatch(r"url\(#([^)]+)\)", flow.get("marker-end"))
            self.assertIsNotNone(marker)
            self.assertIn(marker.group(1), marker_ids)

        forbidden = {"animate", "foreignObject", "image", "text"}
        present = {local_name(element.tag) for element in svg.iter()}
        self.assertFalse(forbidden.intersection(present))

    def test_change_stays_in_the_existing_card_scope(self):
        self.assertTrue(self.card, "KV-cache offload card is missing")
        self.assertNotIn('id="kv-cache-offload"', self.html)
        self.assertEqual(
            "CXL + LPU Memory and Data-Path Expansion",
            normalized_i18n_text(self.html, "products.expansionTitle"),
        )
        self.assertEqual(
            "A programmable CXL/LPU card extends the platform with external memory, "
            "local SSD capacity, QSFP-DD networking, and BMC monitoring. It is aimed "
            "at long-horizon agent state, retrieval indexes, artifact stores, "
            "memory-resident services, networking, and storage offload.",
            normalized_i18n_text(self.html, "products.expansionDesc"),
        )
        self.assertRegex(
            self.card,
            r'(?s)<a\b[^>]*href="#resources"[^>]*>.*?'
            r'data-i18n="products\.docsCta"',
        )
        self.assertNotRegex(
            self.card,
            r"(?:\d+(?:\.\d+)?\s*(?:%|x|×|ns|us|µs|ms|s|GB/s|Gb/s|GBps|"
            r"IOPS|TOPS|TFLOPS|tokens/(?:s|sec)))",
        )


if __name__ == "__main__":
    unittest.main()
