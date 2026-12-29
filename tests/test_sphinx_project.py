from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from utils.loc_sphinxProject import findSphinxConfig


class SphinxConfigTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.docs = self.root / 'docs'
        self.guide = self.docs / 'guide'
        self.guide.mkdir(parents=True)
        self.view = Mock()
        self.view.file_name.return_value = str(self.guide / 'index.rst')
        self.view.window().folders.return_value = [str(self.root)]

    def test_nearest_config_wins(self):
        (self.root / 'conf.py').touch()
        self.assertEqual(findSphinxConfig(self.view), str(self.root / 'conf.py'))
        (self.docs / 'conf.py').touch()
        self.assertEqual(findSphinxConfig(self.view), str(self.docs / 'conf.py'))

    def test_does_not_search_above_open_folder(self):
        (self.root / 'conf.py').touch()
        self.view.window().folders.return_value = [str(self.docs)]
        self.assertIsNone(findSphinxConfig(self.view))

    def test_file_outside_open_folders(self):
        (self.docs / 'conf.py').touch()
        self.view.window().folders.return_value = [str(self.root / 'other')]
        self.assertIsNone(findSphinxConfig(self.view))

    def test_unsaved_view_uses_window_folder_if_available(self):
        (self.root / 'conf.py').touch()
        self.view.file_name.return_value = None
        self.view.window().extract_variables.return_value = {'folder': str(self.root)}
        self.assertEqual(findSphinxConfig(self.view), str(self.root / 'conf.py'))
        self.view.window().extract_variables.return_value = {}
        self.assertIsNone(findSphinxConfig(self.view))
