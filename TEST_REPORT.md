# Execution report — 2026-11-27

## Implemented
Local page rendering and Tesseract fixed-region OCR, date/amount validation, all-review policy, four-sheet XLSX, duplicate-within-batch rejection, template title/aspect checks, input size check, schema validation and literal spreadsheet strings.

## Tested
- Python 3.13.18; PyMuPDF 2.2; Pillow 13.0.0; openpyxl 3.1.5; Tesseract 5.5.0 with English; LibreOffice Calc 25.2.3.2, Linux.
- Four unit tests passed: date/amount and empty handling, missing input rejection, Excel literal-string handling of a formula-like filename, invalid field schema rejection. These are deterministic rules tests, not OCR quality evidence.
- Real CPSC PDF processed locally. The source displayed block 2 CPSC-S-10-0092, block 3 08/28/2010, block 9 FMPS and block 26 $10,416.00. OCR returned reference CPSC-S-10-0092, date 08/28/2010) (invalid, normalized blank), office code FMPS and amount $10,416.00 (normalized 10416.00). These are observational checks against the source, not an independent reviewed ground-truth benchmark.
- Repeated the same permitted real PDF twice: second input rejected as duplicate, recorded in summary. Single-input workbook loaded via openpyxl; LibreOffice headless opened it and exported PDF; first page captured as PNG. The PDF export spanned 15 pages due to wide spreadsheet columns. No Microsoft Excel native opening or recalculation test was run.

## Not tested / blocked
- Label-anchored baseline comparison; independent per-field and scan-quality exact-match evaluation; empty/faint/rotated/ambiguous actual scanned examples; correction workflow beyond direct cell editing; reject accuracy on other real templates. There is no rotation/alignment implementation or reliable in-page skew detection. These remain incomplete acceptance criteria, not passing tests.
- Source scan rights for redistribution and source-vs-workbook image. No generated fixtures, artificial forms, simulated ground truth, remote publication or deployment.
