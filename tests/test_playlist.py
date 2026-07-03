import unittest
from unittest.mock import MagicMock, patch
import os
import sys
import time

# Ensure src is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from download_manager import DownloadManager
from models import DownloadStatus

class TestPlaylistDownload(unittest.TestCase):
    def setUp(self):
        self.manager = DownloadManager()

    @patch('yt_dlp.YoutubeDL')
    def test_playlist_extraction_and_concurrency(self, mock_ydl_class):
        # Mock the extraction of playlist info
        mock_ydl = MagicMock()
        mock_ydl_class.return_value.__enter__.return_value = mock_ydl
        
        mock_ydl.extract_info.return_value = {
            '_type': 'playlist',
            'entries': [
                {'id': 'vid1', 'title': 'First Video Title', 'url': 'http://youtube.com/watch?v=vid1'},
                {'id': 'vid2', 'title': 'Second Video Title', 'url': 'http://youtube.com/watch?v=vid2'},
                {'id': 'vid3', 'title': 'Third Video Title', 'url': 'http://youtube.com/watch?v=vid3'},
                {'id': 'vid4', 'title': 'Fourth Video/Title', 'url': 'http://youtube.com/watch?v=vid4'},
                {'id': 'vid5', 'title': 'Fifth Video Title', 'url': 'http://youtube.com/watch?v=vid5'},
                {'id': 'vid6', 'title': 'Sixth Video Title', 'url': 'http://youtube.com/watch?v=vid6'},
            ]
        }

        # Mock start_download to not actually trigger download threads
        self.manager.start_download = MagicMock(return_value=True)

        status_updates = []
        def status_callback(msg):
            status_updates.append(msg)

        playlist_id = self.manager.download_playlist(
            playlist_url="http://youtube.com/playlist?list=123",
            save_dir="/tmp",
            parts=6,
            format_selector="best",
            status_callback=status_callback
        )

        self.assertIsNotNone(playlist_id)

        # Give the thread a little time to run flat extraction and add downloads
        time.sleep(3.5)

        # Check if the correct number of downloads were added to repo
        downloads = self.manager.get_downloads()
        playlist_downloads = [d for d in downloads if d.metadata and d.metadata.get('playlist_id') == playlist_id]
        
        self.assertEqual(len(playlist_downloads), 6)
        
        # Verify sanitization kept original names but removed slash
        fourth_video = next(d for d in playlist_downloads if d.url.endswith('vid4'))
        self.assertEqual(fourth_video.filename, "Fourth Video_Title.mp4")

        # Verify that start_download was called on the first 5 videos (due to concurrency limit of 5)
        # Because we mocked start_download to do nothing, they never complete, so the active downloads count remains 5,
        # and the 6th video is never started.
        self.assertEqual(self.manager.start_download.call_count, 5)

    @patch('yt_dlp.YoutubeDL')
    def test_playlist_cancellation(self, mock_ydl_class):
        mock_ydl = MagicMock()
        mock_ydl_class.return_value.__enter__.return_value = mock_ydl
        mock_ydl.extract_info.return_value = {
            '_type': 'playlist',
            'entries': [
                {'id': 'vid1', 'title': 'First Video Title', 'url': 'http://youtube.com/watch?v=vid1'},
                {'id': 'vid2', 'title': 'Second Video Title', 'url': 'http://youtube.com/watch?v=vid2'},
            ]
        }

        # Mock start_download to immediately set download status to COMPLETED
        def mock_start(download_id):
            info = self.manager.get_download_by_id(download_id)
            info.status = DownloadStatus.COMPLETED
            self.manager._repository.update_download(info)
            return True
        self.manager.start_download = mock_start

        playlist_id = self.manager.download_playlist(
            playlist_url="http://youtube.com/playlist?list=123",
            save_dir="/tmp",
            parts=6,
            format_selector="best"
        )

        time.sleep(0.5)
        
        # Cancel the playlist
        cancel_result = self.manager.cancel_playlist(playlist_id)
        self.assertTrue(cancel_result)

if __name__ == "__main__":
    unittest.main()
