# KV-Cache CXL Offload Homepage Section Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a bilingual, accessible homepage section that explains KV-cache tiering between GPU HBM and CXL memory through a RISC-V RPU control plane and a DMA data plane.

**Architecture:** Insert one responsive, dependency-free HTML/SVG section between the existing Use Cases and Architecture sections. Extend the existing inline `translations` object with a mirrored `kvOffload` namespace, and protect the result with Python 3.6-compatible structural, accessibility, translation-parity, and JavaScript-syntax tests.

**Tech Stack:** Static HTML5, inline SVG, Tailwind CSS utilities loaded by the existing CDN setup, existing vanilla JavaScript i18n, Python 3.6 `unittest`, Node.js syntax checking.

---

## File Map

- Modify: `index.html` — add the visible section, inline architecture diagram, and English/Chinese `kvOffload` dictionaries.
- Create: `tests/test_kv_cache_offload.py` — verify placement, semantics, accessibility, responsive SVG constraints, translation parity, and inline JavaScript syntax without adding dependencies.
- Reference: `docs/superpowers/specs/2026-07-22-kv-cache-cxl-offload-section-design.md` — approved behavior and acceptance criteria; do not modify during implementation.

### Task 1: Add the tested static architecture and data-flow section

**Files:**
- Create: `tests/test_kv_cache_offload.py`
- Modify: `index.html:498` (between the closing `#use-cases` section and `<!-- Architecture Section -->`)

- [ ] **Step 1: Write the failing structural and accessibility tests**

Create `tests/test_kv_cache_offload.py` with this Python 3.6-compatible content:

```python
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
INDEX = PROJECT / "index.html"


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


class KVCacheOffloadStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX.read_text(encoding="utf-8")
        start = cls.html.find('<section id="kv-cache-offload"')
        end = cls.html.find("<!-- Architecture Section -->", start)
        cls.section = cls.html[start:end] if start >= 0 and end > start else ""

    def svg_root(self):
        self.assertTrue(self.section, "#kv-cache-offload section is missing")
        match = re.search(
            r'(<svg\s+id="kv-offload-diagram".*?</svg>)',
            self.section,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "#kv-offload-diagram SVG is missing")
        return ET.fromstring(match.group(1)), match.group(1)

    def test_section_is_between_use_cases_and_architecture(self):
        use_cases = self.html.find('<section id="use-cases"')
        kv_offload = self.html.find('<section id="kv-cache-offload"')
        architecture = self.html.find("<!-- Architecture Section -->")

        self.assertGreaterEqual(use_cases, 0)
        self.assertGreaterEqual(kv_offload, 0)
        self.assertGreaterEqual(architecture, 0)
        self.assertLess(use_cases, kv_offload)
        self.assertLess(kv_offload, architecture)

    def test_required_callouts_and_components_are_present(self):
        self.assertTrue(self.section, "#kv-cache-offload section is missing")
        callouts = set(re.findall(r'data-callout="([^"]+)"', self.section))
        self.assertEqual(
            {
                "tier-aware-placement",
                "rpu-managed-policy",
                "descriptor-driven-dma",
            },
            callouts,
        )

        root, _ = self.svg_root()
        components = {
            element.attrib["data-component"]
            for element in root.iter()
            if "data-component" in element.attrib
        }
        self.assertEqual(
            {"gpu-hbm", "multi-channel-dma", "riscv-rpu", "cxl-memory"},
            components,
        )

    def test_data_and_control_paths_have_distinct_semantics(self):
        root, _ = self.svg_root()
        flows = {"evict": [], "prefetch": [], "control": []}
        for element in root.iter():
            flow = element.attrib.get("data-flow")
            if flow in flows:
                flows[flow].append(element)

        self.assertEqual(2, len(flows["evict"]))
        self.assertEqual(2, len(flows["prefetch"]))
        self.assertEqual(3, len(flows["control"]))
        for flow in ("evict", "prefetch"):
            for path in flows[flow]:
                self.assertIn("marker-end", path.attrib)
                self.assertNotIn("stroke-dasharray", path.attrib)
        for path in flows["control"]:
            self.assertIn("marker-end", path.attrib)
            self.assertEqual("8 6", path.attrib.get("stroke-dasharray"))

    def test_svg_is_accessible_fluid_and_dependency_free(self):
        root, source = self.svg_root()
        self.assertEqual("img", root.attrib.get("role"))
        self.assertEqual(
            "kv-offload-svg-title kv-offload-svg-desc",
            root.attrib.get("aria-labelledby"),
        )
        self.assertIn("viewBox", root.attrib)
        self.assertNotIn("width", root.attrib)
        self.assertNotIn("height", root.attrib)
        self.assertIn('class="w-full h-auto"', source)

        elements_by_id = {
            element.attrib["id"]: element
            for element in root.iter()
            if "id" in element.attrib
        }
        title = elements_by_id.get("kv-offload-svg-title")
        desc = elements_by_id.get("kv-offload-svg-desc")
        self.assertIsNotNone(title)
        self.assertIsNotNone(desc)
        self.assertEqual("title", local_name(title.tag))
        self.assertEqual("desc", local_name(desc.tag))
        self.assertEqual("kvOffload.svgTitle", title.attrib.get("data-i18n"))
        self.assertEqual("kvOffload.svgDesc", desc.attrib.get("data-i18n"))

        forbidden = {"animate", "foreignObject", "image"}
        self.assertFalse(
            forbidden.intersection(local_name(element.tag) for element in root.iter())
        )
        self.assertIn("grid-cols-1 lg:grid-cols-2", self.section)

    def test_fallback_copy_is_technical_without_unverified_metrics(self):
        self.assertTrue(self.section, "#kv-cache-offload section is missing")
        for phrase in (
            "KV-Cache Offload Across GPU HBM and CXL Memory",
            "Tier-aware placement",
            "RPU-managed policy",
            "Descriptor-driven DMA",
            "GPU HBM",
            "Multi-channel DMA",
            "RISC-V RPU",
            "CXL Memory",
            "Evict cold blocks",
            "Prefetch / promote",
        ):
            self.assertIn(phrase, self.section)
        self.assertNotRegex(
            self.section,
            r"\b\d+(?:\.\d+)?\s*(?:GB/s|GBps|TOPS|TFLOPS|tokens/s)\b",
        )


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests and confirm they fail for the missing feature**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  python3 -m unittest discover -s tests -p "test_kv_cache_offload.py" -v
'
```

Expected: `FAILED (failures=5)`, with failures reporting that `#kv-cache-offload` is missing.

- [ ] **Step 3: Add the minimal responsive section and SVG**

In `index.html`, insert the following complete block after the closing `</section>` for `#use-cases` and before `<!-- Architecture Section -->`:

```html
        <!-- KV-Cache CXL Offload Section -->
        <section id="kv-cache-offload" class="mb-20 scroll-mt-24" aria-labelledby="kv-offload-heading">
            <div class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-10 items-start">
                    <div class="min-w-0 p-6 sm:p-8 lg:p-10">
                        <p class="text-sm font-mono font-bold uppercase tracking-wide text-brand-700 mb-2" data-i18n="kvOffload.eyebrow">CXL KV-Cache Offload</p>
                        <h2 id="kv-offload-heading" class="text-2xl font-serif font-bold text-slate-900 mb-3" data-i18n="kvOffload.title">KV-Cache Offload Across GPU HBM and CXL Memory</h2>
                        <p class="text-sm text-slate-600 leading-relaxed" data-i18n="kvOffload.desc">
                            Active KV blocks stay in GPU HBM while colder, capacity-heavy blocks move into scalable CXL memory. The RISC-V RPU directs placement and prefetch while descriptor-driven DMA moves data between tiers.
                        </p>

                        <ul class="mt-7 space-y-5">
                            <li class="flex gap-4" data-callout="tier-aware-placement">
                                <span class="flex h-8 w-8 flex-none items-center justify-center rounded-full bg-brand-100 font-mono text-xs font-bold text-brand-700" aria-hidden="true">01</span>
                                <div>
                                    <h3 class="font-bold text-slate-900" data-i18n="kvOffload.placementTitle">Tier-aware placement</h3>
                                    <p class="mt-1 text-sm leading-relaxed text-slate-600" data-i18n="kvOffload.placementDesc">Keep the active attention working set in HBM and place colder KV blocks in the larger CXL tier.</p>
                                </div>
                            </li>
                            <li class="flex gap-4" data-callout="rpu-managed-policy">
                                <span class="flex h-8 w-8 flex-none items-center justify-center rounded-full bg-blue-100 font-mono text-xs font-bold text-blue-700" aria-hidden="true">02</span>
                                <div>
                                    <h3 class="font-bold text-slate-900" data-i18n="kvOffload.policyTitle">RPU-managed policy</h3>
                                    <p class="mt-1 text-sm leading-relaxed text-slate-600" data-i18n="kvOffload.policyDesc">Track the working set close to memory and direct eviction, promotion, and prefetch decisions.</p>
                                </div>
                            </li>
                            <li class="flex gap-4" data-callout="descriptor-driven-dma">
                                <span class="flex h-8 w-8 flex-none items-center justify-center rounded-full bg-emerald-100 font-mono text-xs font-bold text-emerald-700" aria-hidden="true">03</span>
                                <div>
                                    <h3 class="font-bold text-slate-900" data-i18n="kvOffload.dmaTitle">Descriptor-driven DMA</h3>
                                    <p class="mt-1 text-sm leading-relaxed text-slate-600" data-i18n="kvOffload.dmaDesc">Move KV blocks between tiers with transfers designed to overlap GPU compute.</p>
                                </div>
                            </li>
                        </ul>
                    </div>

                    <figure class="min-w-0 self-stretch bg-slate-950 p-4 sm:p-6 lg:p-8">
                        <svg id="kv-offload-diagram" role="img" aria-labelledby="kv-offload-svg-title kv-offload-svg-desc" viewBox="0 0 520 650" class="w-full h-auto" xmlns="http://www.w3.org/2000/svg">
                            <title id="kv-offload-svg-title" data-i18n="kvOffload.svgTitle">KV-cache tiering between GPU HBM and CXL memory</title>
                            <desc id="kv-offload-svg-desc" data-i18n="kvOffload.svgDesc">Active KV blocks stay in GPU HBM. A multi-channel DMA engine moves cold blocks to CXL memory and prefetches them back under control of a RISC-V RPU.</desc>
                            <defs>
                                <linearGradient id="kv-offload-background" x1="0%" y1="0%" x2="100%" y2="100%">
                                    <stop offset="0%" stop-color="#0f172a"/>
                                    <stop offset="100%" stop-color="#020617"/>
                                </linearGradient>
                                <marker id="kv-offload-evict-arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">
                                    <path d="M 0 0 L 10 4 L 0 8 Z" fill="#f59e0b"/>
                                </marker>
                                <marker id="kv-offload-prefetch-arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">
                                    <path d="M 0 0 L 10 4 L 0 8 Z" fill="#2dd4bf"/>
                                </marker>
                                <marker id="kv-offload-control-arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">
                                    <path d="M 0 0 L 10 4 L 0 8 Z" fill="#94a3b8"/>
                                </marker>
                            </defs>

                            <rect x="1" y="1" width="518" height="648" rx="20" fill="url(#kv-offload-background)" stroke="#334155" stroke-width="2"/>

                            <g data-component="gpu-hbm">
                                <rect x="25" y="40" width="270" height="135" rx="16" fill="#4c1d95" stroke="#a78bfa" stroke-width="2"/>
                                <text x="160" y="78" text-anchor="middle" fill="#ffffff" font-family="Inter, sans-serif" font-size="20" font-weight="700" data-i18n="kvOffload.svgGpuHbm">GPU HBM</text>
                                <text x="160" y="105" text-anchor="middle" fill="#ddd6fe" font-family="Inter, sans-serif" font-size="13" data-i18n="kvOffload.svgGpuHbmDesc">Hot / active KV blocks</text>
                                <rect x="88" y="124" width="28" height="30" rx="4" fill="#c4b5fd"/>
                                <rect x="126" y="124" width="28" height="30" rx="4" fill="#a78bfa"/>
                                <rect x="164" y="124" width="28" height="30" rx="4" fill="#8b5cf6"/>
                                <rect x="202" y="124" width="28" height="30" rx="4" fill="#7c3aed"/>
                            </g>

                            <g data-component="multi-channel-dma">
                                <rect x="25" y="240" width="270" height="135" rx="16" fill="#3f2b0b" stroke="#fbbf24" stroke-width="2"/>
                                <text x="160" y="293" text-anchor="middle" fill="#ffffff" font-family="Inter, sans-serif" font-size="19" font-weight="700" data-i18n="kvOffload.svgDma">Multi-channel DMA</text>
                                <text x="160" y="323" text-anchor="middle" fill="#fde68a" font-family="Inter, sans-serif" font-size="13" data-i18n="kvOffload.svgDmaDesc">Descriptor data plane</text>
                            </g>

                            <g data-component="cxl-memory">
                                <rect x="25" y="440" width="270" height="135" rx="16" fill="#064e3b" stroke="#34d399" stroke-width="2"/>
                                <text x="160" y="478" text-anchor="middle" fill="#ffffff" font-family="Inter, sans-serif" font-size="20" font-weight="700" data-i18n="kvOffload.svgCxlMemory">CXL Memory</text>
                                <text x="160" y="505" text-anchor="middle" fill="#a7f3d0" font-family="Inter, sans-serif" font-size="13" data-i18n="kvOffload.svgCxlMemoryDesc">Cold / pooled / shared KV blocks</text>
                                <rect x="78" y="525" width="44" height="30" rx="4" fill="#6ee7b7"/>
                                <rect x="138" y="525" width="44" height="30" rx="4" fill="#34d399"/>
                                <rect x="198" y="525" width="44" height="30" rx="4" fill="#10b981"/>
                            </g>

                            <path data-flow="evict" d="M 82 175 V 240" fill="none" stroke="#f59e0b" stroke-width="4" marker-end="url(#kv-offload-evict-arrow)"/>
                            <path data-flow="evict" d="M 82 375 V 440" fill="none" stroke="#f59e0b" stroke-width="4" marker-end="url(#kv-offload-evict-arrow)"/>
                            <path data-flow="prefetch" d="M 238 240 V 175" fill="none" stroke="#2dd4bf" stroke-width="4" marker-end="url(#kv-offload-prefetch-arrow)"/>
                            <path data-flow="prefetch" d="M 238 440 V 375" fill="none" stroke="#2dd4bf" stroke-width="4" marker-end="url(#kv-offload-prefetch-arrow)"/>
                            <text x="102" y="211" fill="#fbbf24" font-family="Inter, sans-serif" font-size="12" font-weight="700" data-i18n="kvOffload.svgEvict">Evict cold blocks</text>
                            <text x="102" y="411" fill="#5eead4" font-family="Inter, sans-serif" font-size="12" font-weight="700" data-i18n="kvOffload.svgPrefetch">Prefetch / promote</text>

                            <path data-flow="control" d="M 355 260 C 325 220, 325 120, 295 108" fill="none" stroke="#94a3b8" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#kv-offload-control-arrow)"/>
                            <path data-flow="control" d="M 335 330 H 295" fill="none" stroke="#94a3b8" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#kv-offload-control-arrow)"/>
                            <path data-flow="control" d="M 355 400 C 325 430, 325 500, 295 508" fill="none" stroke="#94a3b8" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#kv-offload-control-arrow)"/>

                            <g data-component="riscv-rpu">
                                <rect x="335" y="250" width="160" height="160" rx="16" fill="#172554" stroke="#60a5fa" stroke-width="2"/>
                                <circle cx="415" cy="295" r="20" fill="#2563eb" opacity="0.75"/>
                                <path d="M 405 295 H 425 M 415 285 V 305" stroke="#dbeafe" stroke-width="3" stroke-linecap="round"/>
                                <text x="415" y="347" text-anchor="middle" fill="#ffffff" font-family="Inter, sans-serif" font-size="18" font-weight="700" data-i18n="kvOffload.svgRpu">RISC-V RPU</text>
                                <text x="415" y="374" text-anchor="middle" fill="#bfdbfe" font-family="Inter, sans-serif" font-size="12" data-i18n="kvOffload.svgRpuDesc">Control plane</text>
                            </g>

                            <line x1="35" y1="615" x2="85" y2="615" stroke="#2dd4bf" stroke-width="4"/>
                            <text x="98" y="619" fill="#cbd5e1" font-family="Inter, sans-serif" font-size="12" data-i18n="kvOffload.svgLegendData">Data movement</text>
                            <line x1="285" y1="615" x2="335" y2="615" stroke="#94a3b8" stroke-width="3" stroke-dasharray="8 6"/>
                            <text x="348" y="619" fill="#cbd5e1" font-family="Inter, sans-serif" font-size="12" data-i18n="kvOffload.svgLegendControl">Control decisions</text>
                        </svg>
                    </figure>
                </div>
            </div>
        </section>
```

- [ ] **Step 4: Run the focused tests and confirm the section passes**

Run the same command from Step 2.

Expected: `Ran 5 tests` and `OK`.

- [ ] **Step 5: Review and commit the first green increment**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  git diff --check &&
  git diff -- index.html tests/test_kv_cache_offload.py
'
```

Then commit:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  git add index.html tests/test_kv_cache_offload.py &&
  git commit -m "feat: add KV-cache CXL offload architecture"
'
```

### Task 2: Add complete bilingual translations and syntax protection

**Files:**
- Modify: `tests/test_kv_cache_offload.py`
- Modify: `index.html:821` (English dictionary seam before `architecture`)
- Modify: `index.html:970` (Chinese dictionary seam before `architecture`; line numbers shift after Task 1)

- [ ] **Step 1: Add the failing translation-parity and JavaScript-syntax tests**

Add these imports at the top of `tests/test_kv_cache_offload.py`:

```python
import json
import subprocess
```

Add these constants after `INDEX`:

```python
EXPECTED_TRANSLATION_KEYS = {
    "eyebrow",
    "title",
    "desc",
    "placementTitle",
    "placementDesc",
    "policyTitle",
    "policyDesc",
    "dmaTitle",
    "dmaDesc",
    "svgTitle",
    "svgDesc",
    "svgGpuHbm",
    "svgGpuHbmDesc",
    "svgDma",
    "svgDmaDesc",
    "svgCxlMemory",
    "svgCxlMemoryDesc",
    "svgEvict",
    "svgPrefetch",
    "svgRpu",
    "svgRpuDesc",
    "svgLegendData",
    "svgLegendControl",
}

NODE_TRANSLATION_PROBE = r"""
const vm = require("vm");
const source = require("fs").readFileSync(0, "utf8");
const context = {document: {addEventListener() {}}};
vm.createContext(context);
vm.runInContext(
  source.replace("var translations =", "globalThis.__translations ="),
  context
);
process.stdout.write(JSON.stringify(context.__translations));
"""
```

Add this code to `setUpClass`, after assigning `cls.section`:

```python
        cls.inline_scripts = re.findall(
            r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>',
            cls.html,
            re.IGNORECASE | re.DOTALL,
        )
        cls.translation_script = next(
            script for script in cls.inline_scripts if "var translations =" in script
        )
        probe = subprocess.run(
            ["node", "-e", NODE_TRANSLATION_PROBE],
            input=cls.translation_script,
            universal_newlines=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if probe.returncode != 0:
            raise AssertionError(probe.stderr)
        cls.translations = json.loads(probe.stdout)
```

Add these two test methods to `KVCacheOffloadStructureTests`:

```python
    def test_kv_offload_translations_are_complete_and_referenced(self):
        expected_refs = {
            "kvOffload." + key for key in EXPECTED_TRANSLATION_KEYS
        }
        section_refs = set(
            re.findall(r'data-i18n="(kvOffload\.[A-Za-z0-9]+)"', self.section)
        )
        self.assertEqual(expected_refs, section_refs)

        for language in ("en", "zh"):
            self.assertIn("kvOffload", self.translations[language])
            namespace = self.translations[language].get("kvOffload", {})
            self.assertEqual(EXPECTED_TRANSLATION_KEYS, set(namespace))
            for key, value in namespace.items():
                self.assertIsInstance(value, str)
                self.assertTrue(value.strip(), "%s.%s is empty" % (language, key))

        self.assertEqual(
            set(self.translations["en"]["kvOffload"]),
            set(self.translations["zh"]["kvOffload"]),
        )

    def test_all_inline_javascript_parses(self):
        for index, script in enumerate(self.inline_scripts):
            result = subprocess.run(
                ["node", "--check"],
                input=script,
                universal_newlines=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertEqual(
                0,
                result.returncode,
                "inline script %d failed syntax check:\n%s" % (index, result.stderr),
            )
```

- [ ] **Step 2: Run the tests and confirm the missing dictionaries fail**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  python3 -m unittest discover -s tests -p "test_kv_cache_offload.py" -v
'
```

Expected: the original five tests and JavaScript syntax test pass; `test_kv_offload_translations_are_complete_and_referenced` fails because `kvOffload` is absent from the dictionaries.

- [ ] **Step 3: Add the English and Chinese `kvOffload` namespaces**

In the English dictionary, insert this object after `useCases` and before `architecture`:

```javascript
                    kvOffload: {
                        eyebrow: 'CXL KV-Cache Offload',
                        title: 'KV-Cache Offload Across GPU HBM and CXL Memory',
                        desc: 'Active KV blocks stay in GPU HBM while colder, capacity-heavy blocks move into scalable CXL memory. The RISC-V RPU directs placement and prefetch while descriptor-driven DMA moves data between tiers.',
                        placementTitle: 'Tier-aware placement',
                        placementDesc: 'Keep the active attention working set in HBM and place colder KV blocks in the larger CXL tier.',
                        policyTitle: 'RPU-managed policy',
                        policyDesc: 'Track the working set close to memory and direct eviction, promotion, and prefetch decisions.',
                        dmaTitle: 'Descriptor-driven DMA',
                        dmaDesc: 'Move KV blocks between tiers with transfers designed to overlap GPU compute.',
                        svgTitle: 'KV-cache tiering between GPU HBM and CXL memory',
                        svgDesc: 'Active KV blocks stay in GPU HBM. A multi-channel DMA engine moves cold blocks to CXL memory and prefetches them back under control of a RISC-V RPU.',
                        svgGpuHbm: 'GPU HBM',
                        svgGpuHbmDesc: 'Hot / active KV blocks',
                        svgDma: 'Multi-channel DMA',
                        svgDmaDesc: 'Descriptor data plane',
                        svgCxlMemory: 'CXL Memory',
                        svgCxlMemoryDesc: 'Cold / pooled / shared KV blocks',
                        svgEvict: 'Evict cold blocks',
                        svgPrefetch: 'Prefetch / promote',
                        svgRpu: 'RISC-V RPU',
                        svgRpuDesc: 'Control plane',
                        svgLegendData: 'Data movement',
                        svgLegendControl: 'Control decisions'
                    },
```

In the Chinese dictionary, insert this object after `useCases` and before `architecture`:

```javascript
                    kvOffload: {
                        eyebrow: 'CXL KV CACHE 卸载',
                        title: '跨 GPU HBM 与 CXL 内存的 KV Cache 卸载',
                        desc: '将活跃 KV block 保留在 GPU HBM 中，把较冷且占用容量较大的 block 移入可扩展的 CXL memory。RISC-V RPU 负责放置与预取决策，descriptor-driven DMA 在内存层级间移动数据。',
                        placementTitle: '分层感知的数据放置',
                        placementDesc: '将 Attention 的活跃工作集保留在 HBM 中，把较冷的 KV block 放入容量更大的 CXL 层。',
                        policyTitle: 'RPU 管理策略',
                        policyDesc: '在靠近内存的位置跟踪工作集，并指导淘汰、提升和预取。',
                        dmaTitle: '描述符驱动 DMA',
                        dmaDesc: '在层级间搬移 KV block，并将传输设计为可与 GPU 计算重叠。',
                        svgTitle: 'GPU HBM 与 CXL 内存之间的 KV cache 分层',
                        svgDesc: '活跃 KV block 保留在 GPU HBM 中。多通道 DMA engine 在 RISC-V RPU 控制下，将冷 block 移至 CXL memory，并在需要时预取返回。',
                        svgGpuHbm: 'GPU HBM',
                        svgGpuHbmDesc: '热 / 活跃 KV block',
                        svgDma: '多通道 DMA',
                        svgDmaDesc: '描述符数据平面',
                        svgCxlMemory: 'CXL Memory',
                        svgCxlMemoryDesc: '冷 / 池化 / 共享 KV block',
                        svgEvict: '淘汰冷 block',
                        svgPrefetch: '预取 / 提升',
                        svgRpu: 'RISC-V RPU',
                        svgRpuDesc: '控制平面',
                        svgLegendData: '数据移动',
                        svgLegendControl: '控制决策'
                    },
```

Do not change `applyLanguage()`: its existing `[data-i18n]` loop updates HTML and SVG text nodes with `textContent`.

- [ ] **Step 4: Run the complete focused suite and confirm it passes**

Run the command from Step 2.

Expected: `Ran 7 tests` and `OK`.

- [ ] **Step 5: Review and commit the bilingual increment**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  git diff --check &&
  git diff -- index.html tests/test_kv_cache_offload.py
'
```

Then commit:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  git add index.html tests/test_kv_cache_offload.py &&
  git commit -m "feat: localize KV-cache offload section"
'
```

### Task 3: Verify the deployed static response and responsive language states

**Files:**
- Verify: `index.html`
- Verify: `tests/test_kv_cache_offload.py`

- [ ] **Step 1: Run the automated test and whitespace checks from a clean tree**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  python3 -m unittest discover -s tests -p "test_kv_cache_offload.py" -v &&
  git diff --check &&
  git status --short
'
```

Expected: seven passing tests, no whitespace errors, and no uncommitted files.

- [ ] **Step 2: Confirm Nginx serves the edited homepage byte-for-byte**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  curl -kfsS -H "Host: victoryang00.cn" https://127.0.0.1/zettai/ |
  cmp - index.html
'
```

Expected: exit status `0` and no output.

- [ ] **Step 3: Smoke-test English and Chinese layouts in a modern browser**

Open `https://victoryang00.cn/zettai/#kv-cache-offload` at `1440×900` and `390×844`. At each viewport, test English and Chinese by running one of these commands in the browser console and reloading:

```javascript
localStorage.setItem('zettai-language', 'en'); location.reload();
```

```javascript
localStorage.setItem('zettai-language', 'zh'); location.reload();
```

At each of the four viewport/language combinations, run:

```javascript
(() => {
  const section = document.querySelector('#kv-cache-offload');
  const svg = section && section.querySelector('svg');
  const box = svg && svg.getBoundingClientRect();
  const clipped = svg ? [...svg.querySelectorAll('text')].filter(node => {
    const rect = node.getBoundingClientRect();
    return rect.left < box.left - 1 || rect.right > box.right + 1 ||
           rect.top < box.top - 1 || rect.bottom > box.bottom + 1;
  }).map(node => node.textContent.trim()) : [];
  const result = {
    lang: document.documentElement.lang,
    pageOverflow: document.documentElement.scrollWidth >
                  document.documentElement.clientWidth + 1,
    sectionOverflow: section && section.scrollWidth > section.clientWidth + 1,
    clippedSvgLabels: clipped
  };
  console.table(result);
  return result;
})();
```

Expected in all four cases: the section is visible between Use Cases and Architecture, the copy/diagram stack at mobile width, `pageOverflow` and `sectionOverflow` are `false`, and `clippedSvgLabels` is empty.

- [ ] **Step 4: Review the final implementation scope**

Run:

```bash
docker exec nifty_poitras sh -lc '
  cd /www/wwwroot/victoryang00.cn/zettai &&
  git log --stat --oneline -2 &&
  git diff --name-only HEAD~2..HEAD &&
  git status --short --branch
'
```

Expected: the two implementation commits touch only `index.html` and `tests/test_kv_cache_offload.py`; the tree is clean. Do not push: local `master` has no upstream and deployment runs only from `main`.
