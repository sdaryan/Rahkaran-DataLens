"""Use Chrome's normal certificate and download protections."""
from pathlib import Path
from tempfile import mkdtemp

from selenium import webdriver


def open_browser():
    root = Path('downloads').resolve()
    root.mkdir(exist_ok=True)
    directory = mkdtemp(prefix='export-', dir=root)
    options = webdriver.ChromeOptions()
    options.add_experimental_option('prefs', {
        'download.default_directory': directory,
        'download.prompt_for_download': False,
    })
    return webdriver.Chrome(options=options), directory
