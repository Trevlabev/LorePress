# LorePress
Every world deserves a book.

GreenKappa Labs' local-first authoring, editorial design and publishing application for tabletop RPG literature and general creative reference publications. LorePress is **not a game, game master, virtual tabletop or gameplay runtime**.

## Development
Canonical branch: main. No external AI, account, backend or paid computation required for core publishing. No hosted CI until explicitly justified. Do not import proprietary rules text, private project files or unlicensed artwork into this public repository. Preserve user content, explicit revisions and project portability. Never describe a preview or browser print as press-qualified.

## Initial increment
- Structured, editable publication projects and semantic blocks.
- Independent publication blueprints and visual themes.
- Local storage, project JSON import/export and standalone HTML export.
- Browser print/PDF proof; Word and Typst export candidates when implemented.
- Human review required for pagination, typography, rules, accessibility and rights.

## Run
Open index.html in a modern browser, or serve this directory using any static HTTP server. No installation or build step is required.

## Roadmap
1. Publishing foundation and reusable theme/blueprint system.
2. Native project schema, export fidelity and golden reference edition.
3. Artwork placement, advanced composition and pagination.
4. Canonical library and specialized authoring components.
5. Optional intelligent assistance and publication qualification.

Development preview only; not a released production publishing system.

## v0.1 development checkpoint
Application: [index.html](index.html). Five visual themes, eight publication blueprints, eight semantic component types, local autosave, portable .lorepress JSON, standalone HTML, Markdown, browser print proof, image attachment, basic preflight and visibility filtering. No game runtime. The shared content engine passed 53 in-session assertions (eight blueprint validations, forty theme/blueprint render checks, five safety/schema/filter checks). Repository read-back matched the authored file length. Browser interaction and physical-print checks remain unverified. No hosted CI workflows were created or invoked. Word and Typst export are not yet implemented.

Next: reproducible browser tests; separate data model and renderer from UI; Word and Typst proof export; golden reference specimen; automated pagination and print preflight. Player-safe output relies on correct author visibility classification; it does not detect secrets within public prose or artwork. Project files always contain the full manuscript. Local browser storage is not a substitute for exported backups.

## SPF integration checkpoint
LorePress is the authoring and publishing application; the Sourcebook Publishing Framework is a reusable external compiler and reference-template library, not a competing product. The existing SPF v0.2-P archive remains external. Do not upload private archives or artwork to this public repository. The native SPF page/block schema is richer than the browser editor's current schema; do not flatten it or silently discard structured fields.

Local bridge: [tools/spf_bridge.py](tools/spf_bridge.py). It uses Python 3.9+ standard library to inspect the archive, list publication and theme identifiers, optionally verify SHA-256, and reject unsafe ZIP members. A build requires dependencies specified by the original SPF library and explicit trust of its Python compiler. It extracts into a temporary directory, removes the selected pre-existing primary specimens, rebuilds the selected combination, copies fresh Word/PDF/HTML outputs and associated assets to a new destination, and writes a receipt. The trust flag authorizes executing the original Python code; this is not a security sandbox.

```powershell
py tools/spf_bridge.py "SPF_Publication_Library_v0.2-P.zip"
py tools/spf_bridge.py "SPF_Publication_Library_v0.2-P.zip" --book bestiary --theme gothic-archive --output proof-bestiary --trust-compiler
```

The bridge was tested against a checksum-verified library with eight publications and five themes; a fresh bestiary proof generated all three formats and a six-page PDF. Negative checks rejected a wrong checksum, traversal member and untrusted execution. No hosted CI used. This is a local integration candidate, not an integrated browser export, press qualification, or native Word round trip.

Next: retain the complete SPF manuscript schema as a versioned authoring contract; reconcile publication IDs and theme definitions; implement a lossless page/block editor; add a locally invoked export backend; qualify representative long-form and variable-content outputs. Keep custom publications and additional blueprints additive. Existing browser projects must remain readable.


## v0.2 — Browser editorial studio
The default entry point is now `index.html`, a dependency-free responsive application. The prior v0.1 editor remains at `legacy.html`, using its original storage key and file format. Open the repository archive locally or serve the directory through a static web server. No new hosting configuration has been created.

The new studio reads SPF manuscripts with single or explicit column groups, preserves unknown component fields, and provides page and block editing, live preview, theme switching, artwork attachment, undo/redo, page navigation, manuscript search, cover view, browser print, HTML proof, approved-handout HTML, and native SPF JSON export. Save project produces a separate portable .lorepress envelope containing the manuscript, theme and loaded raster artwork; browser autosave does not include image bytes. Imported third-party content stays local. Approval of handouts requires human spoiler review. Browser preview is not a substitute for the original fixed-layout compiler or press qualification.

Qualification: 33 initial model assertions and 42 assertions on the final committed script with a simulated DOM (including initialization, navigation, undo/redo, autosave, project packing and escaping). No actual rendered-browser, device or print testing was completed. No hosted CI workflows were invoked. The next increment is actual browser qualification and reconciliation of edited manuscript export with the original SPF compiler; the existing local bridge still builds the archived specimen rather than an arbitrary edited manuscript. No public deployment was configured.


## v0.3-P — Consolidated editorial-studio candidate
Canonical roadmap: v0.3 Professional Editorial Studio, v0.4 Intelligent Publishing Engine, v0.5 Complete Creative Workspace, then v1.0 Integrated Release Qualification. These milestones supersede the fragmented earlier LP sequence, without dropping functional or release requirements.

The v0.3-P candidate now covers all 15 block types found in the original eight SPF manuscripts, including read-aloud and mechanical checks. Added graphical row/cell/list editors, table column operations, drag-and-drop page and component ordering, cross-column movement with a keyboard-accessible selector, facing-page and focus modes, artwork thumbnails and insertion, reference selection, preflight improvements, pagehide autosave flush and one previous-manuscript recovery checkpoint. Existing SPF data and original v0.1/v0.2 file compatibility remain intact. The recovery checkpoint excludes artwork; exported portable projects include loaded raster assets.

Run the reproducible model/simulated-DOM tests with Node.js:
```powershell
node tests/editor-regression.cjs
```
85 assertions passed against committed application source. These are not actual rendered-browser tests.

Run the real-browser qualification harness locally with Playwright (not yet executed against the committed artifact):
```powershell
py -m pip install playwright
py -m playwright install chromium
py tests/browser_smoke.py --output qa-browser-v03 --spf "SPF_Publication_Library_v0.2-P.zip"
```
The harness covers desktop, tablet, phone, screenshots, edit/undo, theme switching, drag reorder, portable download and optional local imports of the eight original SPF books. Keep QA artifacts private. Direct browser qualification remains blocked in the current session because the container cannot retrieve the GitHub source. No live deployment or hosted CI invoked.

### First v0.4 dependency — edited manuscript compilation
In Publish, download native SPF JSON; use the locally installed original SPF library and its compiler dependencies to generate Word/PDF/HTML:
```powershell
py tools/spf_bridge.py "SPF_Publication_Library_v0.2-P.zip" --manuscript "My-Book.json" --theme gothic-archive --output my-book-proof --trust-compiler
```
The new bridge validates edited manuscripts and references, rejects malformed input, checks referenced bundled assets, builds in temporary storage and records the original manuscript SHA-256. Existing archived-book mode remains. For edited builds an empty cover reference uses the bundled cover. Separate compiler handouts from edited manuscripts are deliberately withheld because the original compiler's handout renderer uses full-book navigation; review the browser handout HTML separately. User input remains unchanged. Newly authored manuscript proof with modified text compiled into all three primary formats; the text was independently found in DOCX, PDF and HTML and the six-page PDF sample was visually reviewed on one changed page. All eight archived manuscript schemas passed bridge validation; seven malformed cases rejected. The tested Python file's Git blob equals the committed source.

### Open qualification and next work
v0.3-P is not a qualified release. Real-browser/device testing, inline rich text with cross-format parity, advanced artwork positioning/cropping, asset autosave and long-manuscript performance remain open. v0.4-P local edited-manuscript build works with original bundled artwork; portable project artwork transfer, integrated browser-driven compilation, adaptive pagination, custom themes, Typst and commercial print qualification remain open. No new infrastructure, paid AI, hosted CI, or private content publication. Continue from actual-browser qualification and closure of these defects rather than repeat the library audit.


## v0.4-P — Portable publication pipeline and local browser service

This is a development candidate, not a qualified release. Portable .lorepress projects now compile via the trusted original SPF archive with their selected theme and referenced custom PNG/JPEG/WebP artwork. The adapter verifies raster type, size and dimensions, normalizes the image into PNG and a generated SVG wrapper using a digest-derived asset name, and stages a copy of the manuscript. The original project and archive remain unchanged. Unreferenced uploaded artwork is not staged. The build receipt contains the original project hash, archive hash, staged manuscript hash, artwork aliases and dimensions, and structural PDF preflight findings.

Install the original SPF compiler dependencies using its requirements and platform instructions, plus Pillow and PyMuPDF. Required native dependencies and fonts vary by platform; the original compiler's Windows setup and Word rendering still require qualification.

### Browser application with local publishing
From the extracted LorePress repository:
```powershell
py -m pip install pillow pymupdf
py tools/local_studio.py "SPF_Publication_Library_v0.2-P.zip" --port 8765 --trust-compiler
```
Open the exact loopback address printed by the command. Use the same port on subsequent launches to preserve the same browser storage origin. Import or create a manuscript, load artwork in Design, select a theme, and open Publish. The Generate publication package control is available when the local service is present; it requests local compilation and downloads a ZIP containing DOCX, PDF, HTML, associated assets and build-receipt.json. The package contains the full manuscript, including GM material. The static browser editor remains available without the service. The service binds to 127.0.0.1 only, requires exact host/origin and a session token, rejects arbitrary file requests, has bounded input, and uses temporary build directories. This is not a general-purpose hosted service or sandbox; trust the supplied original compiler explicitly. No external deployment has been configured.

### Command-line build alternative
```powershell
py tools/spf_bridge.py "SPF_Publication_Library_v0.2-P.zip" --project "My-Book.lorepress" --output my-book-proof --trust-compiler
```
The selected theme comes from the project unless --theme is supplied. Existing --book and --manuscript workflows remain available.

### Reproducible regression
```powershell
node tests/editor-regression.cjs
py tests/publish_regression.py "SPF_Publication_Library_v0.2-P.zip" --trust-compiler
```
Evidence: final editor source passed 85 model/simulated-DOM assertions. Exact committed Python bridge, artwork adapter, local service and publish regression source were matched to locally tested Git blobs. The real compiler produced a six-page PDF, Word document and HTML edition with custom artwork. The local HTTP service produced an intact downloadable ZIP and rejected unauthorized origin/token, wrong MIME, malformed project and arbitrary file path. A deliberately oversized specimen rendered 13 pages instead of six; preflight reported review required. The published proof is not a print certification; heading matching and physical-boundary checks can miss clipping, overlap or omitted content. Native Microsoft Word rendering, original artwork parity across the full matrix, rich-text cross-format parity, custom themes, automatic pagination, long-manuscript performance, persistent asset storage, and actual graphical browser/device testing are still open. Browser navigation was blocked by the execution environment's administrator policy (loopback, file and data URLs); HTTP and simulated-DOM testing are not equivalent to real UI qualification. Separate compiler handouts for edited manuscripts remain withheld pending navigation/spoiler audit. No hosted CI or paid inference was invoked. No private library assets were committed.


## v0.4.1-P — Portable palettes, artwork persistence and review safety

This checkpoint extends the v0.4-P local-first publishing pipeline. It does not supersede its release qualification requirements.

- Design now exposes a six-role custom palette (paper, ink, accent, panel, gold, dark), with body/accent contrast against paper and reset to base theme. The optional palette field in the existing .lorepress envelope is validated as exactly six hex colors. The local compiler stages the palette in a temporary copy of themes/themes.json; the archive is unchanged. Build receipts include custom_palette. Original typography, secondary color, decorative motifs and existing artwork retain their base-theme treatment. Native manuscript-only JSON does not contain the custom palette; use Save project for palette-aware compilation.
- Artwork is stored separately in IndexedDB by a local workspace identifier, with ordered writes and explicit failure reporting. The manuscript, palette and artwork workspace identifier remain in the existing browser storage key. Reopening the same origin restores the artwork; changing publication assigns a separate workspace identifier. The prior-manuscript checkpoint points to its prior artwork workspace. Artwork import checks duplicate names and requires confirmation before replacing a referenced asset. Save/print/HTML and local compilation are gated while artwork is loading. Browser data can be cleared or evicted and pending writes can be lost if interrupted; portable project downloads remain the authoritative backup. No automatic pruning of historical artwork records or multi-tab conflict resolution is implemented.
- Changes to manuscript content or artwork reset player-handout approval. Undo/redo and recovery require fresh approval. Unknown component types on approved pages block separate browser handout export rather than dumping raw data. This is a conservative editorial review safeguard, not automated spoiler detection; existing author-supplied approval lists imported from files remain author-controlled. The original compiler's separate edited-manuscript handouts remain withheld.
- No public deployment, private archive transfer, hosted CI, or paid inference was initiated.

### Qualification evidence
```powershell
node tests/editor-regression.cjs
node tests/editor-state.cjs
py tests/publish_regression.py "SPF_Publication_Library_v0.2-P.zip" --trust-compiler
```
The final committed editor passed 85 existing assertions and 25 new assertions with simulated IndexedDB/DOM (110 total). Covered palette validation and serialization, contrast, artwork restoration/isolation/queued writes, write failure, recovery linkage and approval invalidation. The original checksum-verified SPF archive was copied into temporary storage and its Gothic bestiary compiled with the same six-role palette override logic: six PDF pages, custom text colors confirmed in PDF, accent and ink in Word XML, custom paper/accent in HTML, one changed PDF page visually inspected, unchanged original archive hash. This targeted real-compiler test is not a rerun of the complete updated bridge/local HTTP regression. The extended publishing regression is committed for future local execution; direct GitHub source download failed in the local container and real browser/IndexedDB device testing remains unqualified.

### Next checkpoint
Close actual browser/device, local export and persistence qualification (including storage quota, interruptions and multiple tabs). Then prioritize intelligent page recomposition, explicit page-break controls, rich text with SPF parity, custom typography and illustration sizing/cropping; retain the consolidated v0.3/v0.4/v0.5/1.0 milestones. No version is production-qualified yet.


## v0.4.2-P — Explicit pagination and dual preservation
The standing user-directed preservation policy is in [PRESERVATION.md](PRESERVATION.md). Each substantive checkpoint must be preserved in canonical main and the private Google Drive development archive, with source, test records and available production assets.
Author and Compose now offer explicit continuation-page breaks before a selected component; body/lead text can split at the cursor. Splits preserve ordered component objects, the original page ID and metadata, and existing references. Continuation pages receive a new ID and title; unknown page-level metadata stays on the original page. Text splits preserve exact text and original metadata; the new block has its type and remaining text. Empty-side, invalid-boundary and surrogate-pair splits are rejected. Manuscript changes invalidate handout approvals. Review cross-references for semantic meaning and actual printed pagination after splitting.
Run `node tests/page-breaks.cjs` in addition to the existing two Node regression suites. The 24 page-break assertions passed; the 85 baseline and 25 state assertions passed on the edited source. These are model/simulated-DOM tests, not rendered-browser evidence. Automated adaptive layout and cross-format typography remain pending.
