import unittest
from unittest.mock import MagicMock, patch
import os
import sys

# Ensure src is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from download_manager import DownloadManager

class TestCookiesSupport(unittest.TestCase):
    def setUp(self):
        self.manager = DownloadManager()

    @patch('yt_dlp.YoutubeDL')
    def test_single_video_cookies(self, mock_ydl_class):
        mock_ydl = MagicMock()
        mock_ydl_class.return_value.__enter__.return_value = mock_ydl
        mock_ydl.extract_info.return_value = {
            'filesize': 1000,
            'requested_formats': []
        }

        # Call download with cookies_browser
        self.manager._download_youtube_video(
            url="http://youtube.com/watch?v=123",
            save_path="/tmp/test_cookies.mp4",
            cookies_browser="firefox"
        )

        # Verify that YoutubeDL was initialized with cookiesfrombrowser option
        # We check the arguments passed to YoutubeDL constructor
        found_cookies_option = False
        for call in mock_ydl_class.call_args_list:
            opts = call[0][0]  # First positional argument is the ydl_opts dict
            if 'cookiesfrombrowser' in opts:
                self.assertEqual(opts['cookiesfrombrowser'], ('firefox',))
                found_cookies_option = True
        
        self.assertTrue(found_cookies_option, "cookiesfrombrowser option not found in YoutubeDL constructor args")

    @patch('yt_dlp.YoutubeDL')
    def test_playlist_cookies(self, mock_ydl_class):
        mock_ydl = MagicMock()
        mock_ydl_class.return_value.__enter__.return_value = mock_ydl
        mock_ydl.extract_info.return_value = {
            '_type': 'playlist',
            'entries': [
                {'id': 'vid1', 'title': 'First', 'url': 'http://youtube.com/watch?v=vid1'},
            ]
        }

        # Mock start_download to avoid launching sequential downloads in thread
        self.manager.start_download = MagicMock(return_value=True)

        self.manager.download_playlist(
            playlist_url="http://youtube.com/playlist?list=123",
            save_dir="/tmp",
            parts=6,
            format_selector="best",
            cookies_browser="chrome"
        )

        # Give it a tiny bit of time to launch thread and construct YoutubeDL
        import time
        time.sleep(0.5)

        # Check that 'cookiesfrombrowser': ('chrome',) was passed to YoutubeDL flat extract
        found_cookies_option = False
        for call in mock_ydl_class.call_args_list:
            opts = call[0][0]
            if 'cookiesfrombrowser' in opts:
                self.assertEqual(opts['cookiesfrombrowser'], ('chrome',))
                found_cookies_option = True
                
        self.assertTrue(found_cookies_option, "cookiesfrombrowser option not found in YoutubeDL constructor args for playlist")

if __name__ == "__main__":
    unittest.main()
