# Owner handoff

## Files
- `preview/real_output.xlsx`: authentic locally generated workbook, open in Excel or LibreOffice Calc. Review `records` first and use `field_provenance`, `review_queue`, and `validation_summary` for context. Each normalized value needs comparison with its original source.
- `preview/workbook_records.png`: real LibreOffice PDF-render capture of the records sheet; it is not a screenshot of Excel and not a source-image comparison.
- `preview/client_summary.pdf`: concise prototype status and real run summary. It contains no source scan.
- `src/extract.py`, `config.json`, `requirements.txt`, `tests/test_rules.py`: implementation, observed fixed layout, tested dependencies and unit tests.
- `README.md`, `DATA_CARD.md`, `TEST_REPORT.md`: scope, source and evidence. The original PDF is not included because scan rights and privacy clearance are unresolved.

## Reproduce locally
On a machine with Python 3.13 and Tesseract 5.5 installed on PATH with the English language pack, from the project folder:

```
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
curl -L 'https://www.cpsc.gov/s3fs-public/pdfs/CPSC-S-10-0092.pdf' -o CPSC-S-10-0092.pdf
python src/extract.py CPSC-S-10-0092.pdf --output output.xlsx
```

On Windows use `.venv\Scripts\activate` rather than the Unix activation line. Install Tesseract separately and make its executable available on PATH. The link is an externally hosted real document, not a license to redistribute its scan. The test download here was local; check the file checksum in DATA_CARD.md. Source documents may contain personal information. Do not submit private scans to remote OCR services; this tool processes locally. Delete local source and output files when no longer needed under your own retention policy.

Open the output in a spreadsheet program. Compare each field and its listed page/region with the source document, write verified values in `corrected_value`, and record the review separately. A blank `issue_date` in the current example reflects OCR reading an extra character; do not silently treat it as a valid date. Two review columns are independent, not synchronized. Do not treat any row as approved simply because normalized fields are filled. Rejected files appear only in `validation_summary`. Multiple inputs may be supplied before `--output`; identical contents in a batch are rejected, not inserted twice. This is not a persistent deduplication database.

## Upload and permissions
No upload, commit, push, or deployment has been performed. After authorizing publication and reviewing licensing/privacy, source code and English documentation can be uploaded to a new GitHub repository; check GitHub's current file/size rules and PyMuPDF's AGPL/commercial terms before distributing. The workbook and summary can be uploaded as portfolio downloads only after confirming source-derived values and privacy are appropriate for that audience. Keep scans and credentials local unless separate rights permit redistribution. Do not upload the source scan or its full-page image based only on the CPSC website policy. A GitHub repository is not a running demo; no hosting setup was tested. Verify any uploaded download by opening the actual link, downloading and reopening the current file. Delete or unpublish it through the chosen host if necessary.

## Pending
A larger lawful set from the same template; explicit scan/image redistribution clearance; independent reviewed reference labels; label-anchored comparison; rotation/alignment and scan-quality tests; workbook opening in Microsoft Excel; correction reconciliation; source-versus-workbook screenshot when rights permit. No accuracy, recalculation, hosting or generalization claims are supported.
