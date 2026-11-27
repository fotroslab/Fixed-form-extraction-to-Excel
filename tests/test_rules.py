import json
import sys
import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from extract import normalize, workbook, validate_config
CFG=json.loads((Path(__file__).resolve().parents[1]/'config.json').read_text())

class Rules(unittest.TestCase):
    def test_schema_rejection(self):
        bad=dict(CFG); bad['fields']={}
        with self.assertRaises(ValueError): validate_config(bad)
    def test_empty_date_amount(self):
        self.assertEqual(normalize('issue_date','',CFG)[1],'empty')
        self.assertEqual(normalize('issue_date','13/01/2010',CFG)[0],'')
        self.assertEqual(normalize('amount','1,23.00',CFG)[0],'')
        self.assertEqual(normalize('amount','$10,416.00',CFG)[0],'10416.00')
    def test_missing_file_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'output.xlsx'
            workbook([Path(d)/'missing.pdf'],CFG,out)
            sheet=load_workbook(out)['validation_summary']
            self.assertEqual(sheet['D2'].value,'REJECTED')
    def test_formula_safe(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'=2+2.pdf'; out=Path(d)/'out.xlsx'
            workbook([path],CFG,out)
            cell=load_workbook(out)['validation_summary']['B2']
            self.assertEqual(cell.data_type,'s'); self.assertEqual(cell.value,'=2+2.pdf')

if __name__=='__main__': unittest.main()
