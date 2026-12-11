import unittest
from unittest.mock import patch
from datalens_config import settings


class SettingsTests(unittest.TestCase):
    def config(self, **override):
        values = dict(RAHKARAN_USERNAME='reader', RAHKARAN_PASSWORD='fixture', SALE_URL='https://example.invalid/reports?id=1')
        values.update(override)
        with patch.dict('os.environ', values, clear=True):
            return settings('SALE_URL')

    def test_authorized_report_path(self):
        self.assertEqual(self.config()[0], 'https://example.invalid/reports?id=1')

    def test_credentials_required(self):
        with self.assertRaises(ValueError):
            self.config(RAHKARAN_PASSWORD='')

    def test_reject_plaintext_or_embedded_password(self):
        for url in ['http://example.invalid', 'https://user:fixture@example.invalid']:
            with self.subTest(url=url), self.assertRaises(ValueError) as error:
                self.config(SALE_URL=url)
            self.assertNotIn('fixture', str(error.exception))
