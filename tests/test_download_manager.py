import unittest
from src.download_manager import DownloadManager

class TestDownloadManager(unittest.TestCase):
    def setUp(self):
        self.manager = DownloadManager()

    def test_add_download(self):
        url = "https://httpbin.org/image/png"
        download_id = self.manager.add_download(url)
        self.assertIsNotNone(download_id)

    def test_pause_resume(self):
        url = "https://httpbin.org/image/png"
        download_id = self.manager.add_download(url)
        self.manager.pause_download(download_id)
        self.manager.resume_download(download_id)
        self.assertTrue(self.manager.is_active(download_id))

if __name__ == "__main__":
    unittest.main()
