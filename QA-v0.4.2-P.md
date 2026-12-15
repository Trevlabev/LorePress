# LorePress v0.4.2-P qualification record

Date: 2026-12-15. Tested implementation checkpoint: d7f62c5b91def5396d3aa5dd9e88ad27ba55969a.
Source restored locally from a lossless private Drive snapshot; 12 Git blobs, 166271 bytes, independently verified against Git blob SHA-1 and byte counts. No hosted CI invoked.

- Editor regression: 85/85.
- Editor state regression: 25/25.
- Page-break model regression: 24/24.
- Python source compilation: passed.
- Full portable publication regression: passed, including custom palette and artwork, DOCX/PDF/HTML, provenance, invalid image and palette rejection, authorization, invalid HTTP requests and ZIP delivery.
- Continuation specimen: original SPF Gothic bestiary split into six manuscript pages, seven physical PDF pages including cover. All expected headings located, zero out-of-page words, revised contents verified visually on two affected PDF pages. DOCX and HTML contain continuation heading. Manual split leaves substantial whitespace; no claim of intelligent fit or full Word visual qualification.
- Real Chromium qualification: attempted with the exact restored source, but navigation returned ERR_BLOCKED_BY_ADMINISTRATOR. Real UI/device and persistent browser storage qualification remain open.
- Private Drive preservation: six historical QA artifacts uploaded and their SHA-256 checksums independently matched. The original SPF archive remains unchanged and separate. Source and current QA archive are preserved as a distinct versioned checkpoint. See the private archive for delivery metadata.

Development candidate only. Adaptive pagination, cross-format rich text, full theme typography, advanced artwork positioning, commercial print and native Word compatibility, multi-tab conflicts, real browser tests and public hosting remain open.
