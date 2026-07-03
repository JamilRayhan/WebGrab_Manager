import unittest
from src.download_manager import DownloadManager

class TestDownloadManager(unittest.TestCase):
    def setUp(self):
        self.manager = DownloadManager()

    def test_add_download(self):
        url = "https://httpbin.org/image/png"
        download_id = self.manager.add_download(url, "/tmp/test_download.png", 1)
        self.assertTrue(bool(download_id))

    def test_pause_resume(self):
        url = "https://httpbin.org/image/png"
        download_id = self.manager.add_download(url, "/tmp/test_pause.png", 1)
        self.manager.start_download(download_id)
        # Pause and resume
        self.manager.pause_download(download_id)
        self.manager.resume_download(download_id)
        # Check active
        self.assertTrue(self.manager._executor.is_download_active(download_id))

if __name__ == "__main__":
    unittest.main()
