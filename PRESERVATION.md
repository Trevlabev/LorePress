# LorePress preservation and release protocol

Effective 2026-12-15. User directive: keep the repository and Google Drive current during autonomous development.

- Canonical code: Trevlabev/LorePress, main.
- Private production archive: connected GreenKappa Labs Drive, LorePress — Development Archives.
- At each substantive checkpoint, preserve the complete source snapshot pinned to its Git commit, build/test instructions, manifests, reproducible tests, and generated production/QA artifacts that are available. Preserve historical revisions; do not replace unrelated source materials.
- Retain the existing private SPF archive as an external dependency; never copy private manuscripts or artwork into public GitHub.
- Verify repository read-back, archive contents, checksums where supported, and Drive read-back. Record missing evidence, inaccessible artifacts, and unqualified capabilities. A source snapshot is not a release qualification.
- Prefer local validation and zero hosted CI usage under the existing compute-conservation policy.
- No credentials, private connector tokens, or local service session tokens in either archive.
- Do not claim that a checkpoint is dual-preserved until both destinations have been verified. If a binary archive cannot be transferred, store a lossless, recoverable source snapshot in Drive with extraction instructions and report that format explicitly.
- Continue autonomously within active sessions; no implicit background execution.
