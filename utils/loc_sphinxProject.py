import os
from pathlib import Path


def findSphinxConfig(view):
    """Find the nearest readable conf.py within the view's open folder."""
    window = view.window()
    if not window:
        return None

    folders = {Path(folder).resolve() for folder in window.folders()}
    filename = view.file_name()
    if filename:
        directories = Path(filename).resolve().parents
        if folders.isdisjoint(directories):
            return None
    else:
        # An unsaved view has no parent chain. Keep the top-folder fallback.
        folder = window.extract_variables().get('folder')
        directories = [Path(folder)] if folder else []

    for directory in directories:
        config = directory / 'conf.py'
        if config.is_file() and os.access(config, os.R_OK):
            return str(config)
        if directory in folders:
            break
    return None
