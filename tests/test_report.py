import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import jdatetime

ROOT = Path(__file__).resolve().parents[1]


class OfflineReport(unittest.TestCase):
    def test_pdf_from_synthetic_sales(self):
        with TemporaryDirectory() as work:
            db = sqlite3.connect(Path(work) / 'RowData.db')
            with db:
                db.execute('CREATE TABLE HourlySale ([فروش], [نام کالا], [تاریخ فاکتور], [حوزه فروش], [فروشنده], [مقدار به واحد اصلی] INTEGER, [مبلغ خالص] INTEGER)')
                date = jdatetime.datetime.now().strftime('%Y/%m/%d')
                for item in ['موبایل آزمایشی', 'قاب آزمایشی']:
                    db.execute('INSERT INTO HourlySale VALUES (?,?,?,?,?,?,?)', ('آزمایشی', item, date, 'خرده', 'نمونه', 1, 10))
            db.close()
            subprocess.run([sys.executable, ROOT / 'CashTypeSale.py'], cwd=work,
                           env={**os.environ, 'MPLBACKEND': 'Agg'}, check=True)
            pdf, = (Path(work) / 'cashtype_reports').glob('*.pdf')
            self.assertTrue(pdf.read_bytes().startswith(b'%PDF-'))
