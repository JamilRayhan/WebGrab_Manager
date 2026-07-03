import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from PyQt5.QtWidgets import QApplication, QLineEdit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import idm_ui
from config import ConfigManager


class IDMUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_browse_file_uses_directory_dialog(self):
        ui = idm_ui.IDMUI.__new__(idm_ui.IDMUI)
        ui.path_input = QLineEdit()
        ui.config_manager = ConfigManager()

        with patch.object(idm_ui.QFileDialog, "getExistingDirectory", return_value="/tmp/custom-downloads") as mock_directory_dialog, \
             patch.object(idm_ui.QFileDialog, "getSaveFileName", side_effect=AssertionError("browse_file should use a directory picker")):
            ui.browse_file()

        self.assertEqual(ui.path_input.text(), "/tmp/custom-downloads")
        mock_directory_dialog.assert_called_once()


if __name__ == "__main__":
    unittest.main()
