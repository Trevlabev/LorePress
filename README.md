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
