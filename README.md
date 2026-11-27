# R05 — Fixed-form extraction to Excel

Self-initiated portfolio prototype; not a client engagement. Builder: fotroslab (https://github.com/fotroslab).

This local command-line prototype renders page 1 of one observed 2005 SF 1449 scan geometry, runs Tesseract on four fixed regions, and exports one reviewable row per accepted PDF. It is not a general form reader. All values require manual verification; syntactic validity is not OCR correctness. A rejection is logged for each input that cannot be processed. No LLM or cloud upload is used.

## Field contract and intentional adaptation
- `document_ref`: block 2 contract number.
- `issue_date`: block 3 **award/effective date**, not the solicitation issue date.
- `category_code`: block 9 **issuing office code**, not a product category or classification. This is an explicit semantic adaptation to a real form; do not interpret it as a category. If the business requires a true category, this template/contract must be revised.
- `amount`: block 26 total award amount, USD; an award amount is not a payment or revenue.

Machine raw text, normalized value, second OCR-mode output, page, fractional pixel bounding box and reason are preserved in `field_provenance`. `corrected_value` is a blank manual-entry column in both the provenance and queue sheets. Corrections entered in one sheet do not propagate to the other or to `records`: there is no automated reconciliation or approval. The user must check and carry corrections deliberately. `validation_summary` accounts for rejections. Formulas supplied as text are written as literal string cells.

## Local execution
See HANDOFF.md for exact installation, example, review and safe upload instructions. Requires Python 3.13, Tesseract 5.5 with English data and dependencies in requirements.txt. PyMuPDF is AGPL-3.0 or commercial; verify its terms for your distribution before publishing. No publication is authorized by this delivery.

## Boundaries
This is an early prototype, not a completed original acceptance scope. No rotation/alignment is implemented; PDF rotation metadata is rejected, but small rotation inside the page is not reliably detected. A title and page-aspect check do not prove layout matches: all records are flagged. Fixed coordinates were tuned to one scan and may fail on other scans or revised forms. PSM 7 vs PSM 6 are two OCR modes on the same crop, not a comparison with label-anchored extraction. There is no reviewed independent ground truth, per-field accuracy, scan-quality breakdown, or calibrated threshold. Source scans have not been cleared for public redistribution; they are not included. The example source has names and signatures: do not publish scans or screenshots of them without independent rights/privacy clearance. Workbook figures are unverified OCR output. No Excel native verification, workbook recalculation test, browser demo, or public deployment was performed.
