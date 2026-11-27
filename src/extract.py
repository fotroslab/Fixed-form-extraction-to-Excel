"""Conservative, single-template local extraction; not an approval system."""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pymupdf
from PIL import Image
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

FIELDS = ('document_ref', 'issue_date', 'category_code', 'amount')
MAX_BYTES = 25 * 1024 * 1024


def safe_cell(value):
    # Force string cell type; even strings beginning with formula indicators remain literal.
    return '' if value is None else str(value)


def normalize(name, raw, cfg):
    s = raw.strip()
    if not s:
        return '', 'empty'
    if name == 'issue_date':
        try:
            return datetime.strptime(s, cfg['date_format']).date().isoformat(), ''
        except ValueError:
            return '', 'invalid or ambiguous date'
    if name == 'amount':
        s = s.removeprefix('$').strip()
        if not re.fullmatch(r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{2})', s):
            return '', 'invalid or ambiguous USD amount'
        try:
            return format(Decimal(s.replace(',', '')), '.2f'), ''
        except InvalidOperation:
            return '', 'invalid amount'
    if name == 'document_ref' and not re.fullmatch(r'[A-Z0-9]+(?:-[A-Z0-9]+)+', s):
        return '', 'invalid reference format'
    if name == 'category_code' and not re.fullmatch(r'[A-Z0-9]{2,12}', s):
        return '', 'invalid issuing office code'
    return s, ''


def validate_config(cfg):
    if tuple(cfg['fields']) != FIELDS:
        raise ValueError('field schema or column order is invalid')
    if cfg['page'] != 1 or cfg['decimal_separator'] != '.' or cfg['group_separator'] != ',':
        raise ValueError('unsupported page or number separators')
    if cfg['date_format'] != '%m/%d/%Y':
        raise ValueError('unsupported date format')
    for field in FIELDS:
        box = cfg['fields'][field]['region']
        if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
            raise ValueError('invalid region: ' + field)


def ocr(image, psm):
    from io import BytesIO
    buf = BytesIO()
    image.save(buf, format='PNG')
    result = subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', str(psm), '-l', 'eng'],
                            input=buf.getvalue(), capture_output=True, check=True, timeout=90)
    return ' '.join(result.stdout.decode('utf-8').split())


def extract(path, cfg):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError('file exceeds 25 MiB limit')
    doc = pymupdf.open(path)
    try:
        if doc.is_encrypted or len(doc) < 1:
            raise ValueError('encrypted or empty PDF')
        page = doc[0]
        if page.rotation != 0:
            raise ValueError('rotated PDF page is not supported')
        if abs(page.rect.width / page.rect.height - cfg['aspect_ratio']) > cfg['aspect_tolerance']:
            raise ValueError('page geometry does not match template')
        pix = page.get_pixmap(dpi=cfg['render_dpi'], alpha=False)
        image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        header = ocr(image.crop((int(image.width*.05), int(image.height*.035), int(image.width*.95), int(image.height*.075))), 6).upper()
        if not all(word in header for word in ('SOLICITATION', 'CONTRACT', 'COMMERCIAL')):
            raise ValueError('template title not detected; rotation, skew or mismatch')
        values = []
        for field in FIELDS:
            box = cfg['fields'][field]['region']
            crop = image.crop((int(box[0]*image.width), int(box[1]*image.height), int(box[2]*image.width), int(box[3]*image.height)))
            primary, alternative = ocr(crop, 7), ocr(crop, 6)
            norm, issue = normalize(field, primary, cfg)
            reason = 'Manual review required: OCR/type validity does not prove correctness'
            if issue: reason += '; ' + issue
            if primary != alternative: reason += '; OCR modes disagree'
            values.append((field, primary, norm, alternative, reason, json.dumps(box)))
        return values
    finally:
        doc.close()


def workbook(inputs, cfg, output):
    wb = Workbook(); wb.remove(wb.active)
    sheets = {n: wb.create_sheet(n) for n in ('records','field_provenance','review_queue','validation_summary')}
    sheets['records'].append(['input_id','source_file','document_ref','issue_date','category_code','amount','status'])
    sheets['field_provenance'].append(['input_id','field','meaning','raw_value','normalized_value','alternative_ocr','corrected_value','page','region_fraction_xyxy','status','reason'])
    sheets['review_queue'].append(['input_id','field','raw_value','normalized_value','corrected_value','reason'])
    sheets['validation_summary'].append(['input_id','source_file','sha256','status','reason'])
    seen=set()
    for i, path in enumerate(inputs, 1):
        ident=f'input-{i:04d}'; digest=''
        try:
            if path.stat().st_size > MAX_BYTES: raise ValueError('file exceeds 25 MiB limit')
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in seen: raise ValueError('duplicate content in this batch')
            seen.add(digest)
            values=extract(path,cfg)
            sheets['records'].append([ident,path.name,*[v[2] for v in values],'REVIEW'])
            for field, raw, norm, alternative, reason, box in values:
                sheets['field_provenance'].append([ident,field,cfg['fields'][field]['meaning'],raw,norm,alternative,'',1,box,'REVIEW',reason])
                sheets['review_queue'].append([ident,field,raw,norm,'',reason])
            sheets['validation_summary'].append([ident,path.name,digest,'REVIEW','All fields need source verification'])
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            sheets['validation_summary'].append([ident,path.name,digest,'REJECTED',str(exc)])
    for sheet in sheets.values():
        sheet.freeze_panes='B2'; sheet.auto_filter.ref=sheet.dimensions
        for cell in sheet[1]:
            cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='193A50')
        for row in sheet.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, str):
                    cell.value=safe_cell(cell.value); cell.data_type='s'
        for col in sheet.columns:
            letter=col[0].column_letter
            sheet.column_dimensions[letter].width=min(55,max(14,max(len(str(c.value or '')) for c in col)+2))
    output.parent.mkdir(parents=True,exist_ok=True)
    wb.save(output)


def main():
    parser=argparse.ArgumentParser(description='Extract a single SF 1449 scan layout for manual review.')
    parser.add_argument('pdf',nargs='+',type=Path); parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--config',type=Path,default=Path(__file__).resolve().parents[1]/'config.json')
    args=parser.parse_args(); cfg=json.loads(args.config.read_text(encoding='utf8'))
    try:
        validate_config(cfg)
    except (KeyError, TypeError, ValueError) as exc:
        parser.error(f'Invalid config: {exc}')
    if any(args.output.resolve() == p.resolve() for p in args.pdf):
        parser.error('Output must not overwrite an input')
    workbook(args.pdf,cfg,args.output)
    print('Workbook written:',args.output)

if __name__=='__main__': main()
