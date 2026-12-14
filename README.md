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
