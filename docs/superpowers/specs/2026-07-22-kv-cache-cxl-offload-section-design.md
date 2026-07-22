# KV-Cache CXL Offload Homepage Section Design

## Summary

Add a bilingual technical architecture and data-flow section to `index.html` that explains how ZettEngine tiers KV-cache data between GPU HBM and CXL memory. The section will present the RISC-V RPU as the control plane for placement, eviction, and prefetch decisions, and the multi-channel DMA engine as the data plane for moving KV blocks.

This is a documentation and product-communication change. It does not add a KV-cache runtime, CXL driver, benchmark implementation, or performance guarantee.

## Goals

- Explain the hot-tier/cold-tier KV-cache flow at a glance.
- Distinguish RPU control decisions from DMA data movement.
- Reuse the architecture described in `Zettai_White_Paper.pdf` and `ZettEngine_CXL_PitchDeck_v1.pdf` without adding unsupported claims.
- Match the existing homepage's visual system, bilingual behavior, and responsive layout.
- Keep the section static, accessible, and dependency-free.

## Non-Goals

- Implementing KV-cache allocation, attention kernels, offload policy, CXL access, or DMA control in software.
- Publishing latency, bandwidth, throughput, memory-savings, or cost claims that are not backed by measured results in this repository.
- Replacing or redesigning the existing general Architecture section.
- Adding animation, a simulator, an interactive calculator, or new frontend dependencies.

## Placement and Structure

Insert a new `<section id="kv-cache-offload">` after the Use Cases section and before the existing general Architecture section in `index.html`.

The section uses a two-column layout on desktop and a single stacked layout on smaller screens:

1. The text column contains an eyebrow, headline, explanatory paragraph, and three technical callouts.
2. The diagram column contains a native inline SVG with the four primary components and a compact legend.

No navigation item is added. The new section is additive and leaves the surrounding sections unchanged.

## Content

The English headline is:

> KV-Cache Offload Across GPU HBM and CXL Memory

The supporting copy explains that active KV blocks stay in GPU HBM while colder, capacity-heavy blocks move to scalable CXL memory. It describes the architecture as being designed to overlap transfers with GPU compute, without promising that stalls are eliminated.

The three callouts are:

1. **Tier-aware placement** — hot blocks remain close to compute while cold blocks use the larger CXL tier.
2. **RPU-managed policy** — the RISC-V RPU tracks the working set and directs eviction and prefetch.
3. **Descriptor-driven DMA** — the DMA engine moves blocks between tiers and is designed to overlap data movement with GPU work.

Equivalent, natural Chinese copy will be provided through the existing translation dictionary. Technical acronyms such as GPU, HBM, KV cache, RPU, DMA, and CXL remain unchanged where that improves clarity.

## Architecture Diagram and Data Flow

The inline SVG contains four labeled components:

- **GPU HBM** — the hot tier containing active KV blocks used by attention.
- **Multi-channel DMA** — the block-transfer data plane.
- **RISC-V RPU** — the control plane for working-set tracking, placement, eviction, and prefetch.
- **CXL Memory** — the larger tier for cold, pooled, and shared KV blocks.

The diagram uses:

- A solid HBM-to-CXL path labeled **Evict cold blocks**.
- A solid CXL-to-HBM path labeled **Prefetch / promote**.
- Dashed RPU control paths to the DMA engine and memory tiers.
- A small legend distinguishing **Data movement** from **Control decisions**.

The RPU is visually adjacent to, but not placed inline with, the main data path so the diagram does not imply that KV payloads pass through the processor. The DMA engine sits on the solid transfer path.

## Visual and Responsive Design

- Reuse the homepage's existing Tailwind utility classes, slate/brand/emerald palette, rounded cards, borders, typography, and spacing.
- Use a fluid SVG `viewBox`; do not use fixed viewport-sized dimensions.
- Keep labels readable without horizontal scrolling at mobile widths.
- Stack the copy above the diagram on small screens.
- Use restrained color coding for hot HBM, the transfer path, control signals, and CXL capacity while maintaining readable contrast.
- Do not add CSS files, JavaScript libraries, or animated effects.

## Internationalization

Every user-facing text node outside the SVG and every translatable SVG label receives a `data-i18n` key under a new `kvOffload` namespace in both the English and Chinese dictionaries.

The visible English HTML acts as the initial fallback, consistent with the current page. Both dictionaries must have identical key sets so language switching never leaves mixed-language labels.

## Accessibility

- Give the section a heading connected to the content hierarchy.
- Add `role="img"`, an SVG `<title>`, and an SVG `<desc>` describing the tiering flow.
- Translate the SVG title and description through the same language system used by visible labels.
- Do not encode data-flow meaning by color alone: line style, arrow direction, labels, and the legend also convey it.
- Preserve readable text contrast and avoid animation or motion-dependent meaning.

## Error Handling and Compatibility

The feature introduces no network request, user input, or asynchronous state, so it adds no runtime error path. The diagram uses native SVG rather than an external image, which keeps it available if third-party CDN assets fail. Existing language-switching behavior remains the only dynamic dependency.

The markup must remain compatible with the repository's GitHub Pages/Jekyll static deployment and current CDN-hosted Tailwind setup.

## Verification

Verification will include:

1. A focused automated structural check that confirms the new section, required diagram elements, accessibility metadata, and translation namespace exist.
2. A translation parity check confirming that the English and Chinese `kvOffload` dictionaries expose the same keys and that every new `data-i18n` reference resolves.
3. JavaScript syntax validation for the inline translation/configuration code.
4. A browser smoke check at representative desktop and mobile widths, including both language states.
5. A final diff review confirming that only the new section, its translations, the focused test/check, and planning documentation changed.

## Acceptance Criteria

- The new section appears between Use Cases and Architecture.
- The diagram clearly separates GPU HBM, DMA, RISC-V RPU, and CXL memory.
- Eviction, prefetch/promotion, data movement, and control decisions are visibly distinguishable.
- English and Chinese language modes render complete, equivalent content.
- The section is usable at desktop and mobile widths without clipping or horizontal scrolling.
- SVG accessibility metadata is present and meaningful.
- No unsupported measured-performance claim, new dependency, or runtime implementation claim is introduced.
