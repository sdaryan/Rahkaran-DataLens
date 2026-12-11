"""Local settings; configuration errors never echo secrets or tenant URLs."""
import os
from urllib.parse import urlsplit


def required(name):
    value = os.environ.get(name, '')
    if not value.strip():
        raise ValueError(f'Set {name} before running this job')
    return value


def https_url(name):
    value = required(name)
    parts = urlsplit(value)
    if parts.scheme != 'https' or not parts.hostname or parts.username is not None:
        raise ValueError(f'{name} must be an HTTPS URL without embedded credentials')
    return value


def settings(report_key):
    return https_url(report_key), required('RAHKARAN_USERNAME'), required('RAHKARAN_PASSWORD')
