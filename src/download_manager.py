"""
SOLID-compliant Download Manager Implementation
"""
from abc import ABC, abstractmethod
import threading
import requests
import os
import time
import subprocess
import json
import re
import shutil
from glob import glob
from datetime import datetime
from typing import List, Dict, Optional, Callable

try:
    import yt_dlp
    from yt_dlp.utils import DownloadError
    YT_DLP_AVAILABLE = True
except ImportError:
    yt_dlp = None
    DownloadError = Exception
    YT_DLP_AVAILABLE = False

try:
    import imageio_ffmpeg
    IMAGEIO_FFMPEG_AVAILABLE = True
except ImportError:
    imageio_ffmpeg = None
    IMAGEIO_FFMPEG_AVAILABLE = False

# Import shared models
from models import DownloadStatus, DownloadInfo

# Import our SOLID-compliant components
from storage_interface import IDownloadStorage, JSONDownloadStorage
from progress_tracker import IProgressTracker, QtProgressTracker
from download_worker import IDownloadWorker, MultiPartDownloadWorker

class IDownloadManager(ABC):
    """Main interface for download management operations"""
    
    @abstractmethod
    def add_download(self, url: str, save_path: str, parts: int) -> str:
        """Add a new download and return its ID"""
        pass
    
    @abstractmethod
    def start_download(self, download_id: str) -> bool:
        """Start a download by ID"""
        pass
    
    @abstractmethod
    def pause_download(self, download_id: str) -> bool:
        """Pause a download by ID"""
        pass
    
    @abstractmethod
    def resume_download(self, download_id: str) -> bool:
        """Resume a download by ID"""
        pass
    
    @abstractmethod
    def cancel_download(self, download_id: str) -> bool:
        """Cancel a download by ID"""
        pass
    
    @abstractmethod
    def get_downloads(self) -> List[DownloadInfo]:
        """Get all downloads"""
        pass
    
    @abstractmethod
    def get_download_history(self) -> List[DownloadInfo]:
        """Get download history"""
        pass

class IDownloadRepository(ABC):
    """Interface for download data management"""
    
    @abstractmethod
    def add_download(self, download_info: DownloadInfo) -> bool:
        """Add download to repository"""
        pass
    
    @abstractmethod
    def get_download(self, download_id: str) -> Optional[DownloadInfo]:
        """Get download by ID"""
        pass
    
    @abstractmethod
    def update_download(self, download_info: DownloadInfo) -> bool:
        """Update download information"""
        pass
    
    @abstractmethod
    def remove_download(self, download_id: str) -> bool:
        """Remove download from repository"""
        pass
    
    @abstractmethod
    def get_all_downloads(self) -> List[DownloadInfo]:
        """Get all downloads"""
        pass

class InMemoryDownloadRepository(IDownloadRepository):
    """In-memory implementation of download repository"""
    
    def __init__(self, storage: IDownloadStorage):
        self._downloads: Dict[str, DownloadInfo] = {}
        self._storage = storage
        self._load_from_storage()
    
    def _load_from_storage(self):
        """Load downloads from persistent storage"""
        self._downloads = self._storage.load_downloads()
    
    def _save_to_storage(self):
        """Save downloads to persistent storage"""
        return self._storage.save_downloads(self._downloads)
    
    def add_download(self, download_info: DownloadInfo) -> bool:
        """Add download to repository"""
        self._downloads[download_info.id] = download_info
        return self._save_to_storage()
    
    def get_download(self, download_id: str) -> Optional[DownloadInfo]:
        """Get download by ID"""
        return self._downloads.get(download_id)
    
    def update_download(self, download_info: DownloadInfo) -> bool:
        """Update download information"""
        if download_info.id in self._downloads:
            self._downloads[download_info.id] = download_info
            return self._save_to_storage()
        return False
    
    def remove_download(self, download_id: str) -> bool:
        """Remove download from repository"""
        if download_id in self._downloads:
            del self._downloads[download_id]
            return self._save_to_storage()
        return False
    
    def get_all_downloads(self) -> List[DownloadInfo]:
        """Get all downloads"""
        return list(self._downloads.values())

class DownloadExecutor:
    """Handles the execution of downloads using worker pattern"""
    
    def __init__(self, worker: IDownloadWorker, progress_tracker: IProgressTracker):
        self.worker = worker
        self.progress_tracker = progress_tracker
        self._active_downloads: Dict[str, Dict] = {}  # Store control events
    
    def execute_download(self, download_info: DownloadInfo) -> bool:
        """Execute a download asynchronously"""
        if download_info.id in self._active_downloads:
            return False  # Already active
        
        # Create control events
        paused_event = threading.Event()
        cancelled_event = threading.Event()
        paused_event.set()  # Start in resumed state
        
        self._active_downloads[download_info.id] = {
            'paused': paused_event,
            'cancelled': cancelled_event,
            'thread': None
        }
        
        # Start progress tracking
        self.progress_tracker.start_tracking(download_info.id)
        
        # Start download in separate thread
        download_thread = threading.Thread(
            target=self._download_worker_wrapper,
            args=(download_info, paused_event, cancelled_event)
        )
        download_thread.daemon = True
        self._active_downloads[download_info.id]['thread'] = download_thread
        download_thread.start()
        
        return True
    
    def _download_worker_wrapper(self, download_info: DownloadInfo,
                                paused_event: threading.Event,
                                cancelled_event: threading.Event):
        """Wrapper for download worker with cleanup"""
        try:
            download_info.status = DownloadStatus.DOWNLOADING
            self.progress_tracker.update_status(download_info.id, download_info.status.value)
            
            self.worker.start_download(download_info, paused_event, cancelled_event)
            
        except Exception as e:
            download_info.error_message = str(e)
            download_info.status = DownloadStatus.ERROR
        finally:
            # Cleanup
            if download_info.id in self._active_downloads:
                del self._active_downloads[download_info.id]
            
            self.progress_tracker.update_status(download_info.id, download_info.status.value)
            self.progress_tracker.stop_tracking(download_info.id)
    
    def pause_download(self, download_id: str) -> bool:
        """Pause a download"""
        if download_id in self._active_downloads:
            self._active_downloads[download_id]['paused'].clear()
            return True
        return False
    
    def resume_download(self, download_id: str) -> bool:
        """Resume a download"""
        if download_id in self._active_downloads:
            self._active_downloads[download_id]['paused'].set()
            return True
        return False
    
    def cancel_download(self, download_id: str) -> bool:
        """Cancel a download"""
        if download_id in self._active_downloads:
            self._active_downloads[download_id]['cancelled'].set()
            return True
        return False
    
    def is_download_active(self, download_id: str) -> bool:
        """Check if download is currently active"""
        return download_id in self._active_downloads

class DownloadManager(IDownloadManager):
    """
    Main Download Manager following SOLID principles:
    - Single Responsibility: Coordinates download operations
    - Open/Closed: Extensible through dependency injection
    - Liskov Substitution: Implements interface properly
    - Interface Segregation: Uses focused interfaces
    - Dependency Inversion: Depends on abstractions
    """
    
    def __init__(self, 
                 repository: IDownloadRepository = None,
                 progress_tracker: IProgressTracker = None,
                 download_worker: IDownloadWorker = None):
        # Dependency injection with sensible defaults
        self._repository = repository or InMemoryDownloadRepository(JSONDownloadStorage())
        self._progress_tracker = progress_tracker or QtProgressTracker()
        self._executor = DownloadExecutor(
            download_worker or MultiPartDownloadWorker(self._progress_tracker),
            self._progress_tracker
        )
        self._youtube_controls: Dict[str, Dict[str, threading.Event]] = {}
        self._active_playlists: Dict[str, threading.Event] = {}
        self._download_counter = self._get_max_counter()
    
    def _get_max_counter(self) -> int:
        """Get the maximum counter from existing downloads"""
        downloads = self._repository.get_all_downloads()
        if not downloads:
            return 0
        return max([int(d.id.split('_')[1]) for d in downloads], default=0)

    YDL_VIDEO_BEST_SELECTOR = "bestvideo+bestaudio/best"
    YDL_AUDIO_BEST_SELECTOR = "bestaudio/best"
    YDL_VIDEO_PROGRESSIVE_SELECTOR = "best[ext=mp4][vcodec!=none][acodec!=none]/best[vcodec!=none][acodec!=none]"
    
    def _generate_download_id(self) -> str:
        """Generate unique download ID"""
        self._download_counter += 1
        return f"download_{self._download_counter}_{int(time.time())}"
    
    def _get_file_info(self, url: str, save_path: str) -> tuple:
        """Get file information from URL"""
        try:
            response = requests.head(url, allow_redirects=True, timeout=10)
            file_size = int(response.headers.get('content-length', 0))
            filename = os.path.basename(save_path) or os.path.basename(url.split('?')[0])
            return file_size, filename
        except Exception:
            return 0, os.path.basename(save_path) or "unknown_file"
    
    def _is_youtube_url(self, url: str) -> bool:
        """Check if URL is from YouTube"""
        youtube_patterns = [
            r'(?:youtube\.com\/watch\?v=)',
            r'(?:youtu\.be\/)',
            r'(?:youtube\.com\/embed\/)',
            r'(?:youtube\.com\/v\/)',
            r'(?:youtube:)'  # For yt-dlp format
        ]
        return any(re.search(pattern, url, re.IGNORECASE) for pattern in youtube_patterns)

    def _normalize_youtube_format_selector(self, format_selector: str) -> str:
        """Convert UI-friendly format keys into valid yt-dlp format selectors."""
        selector = (format_selector or "best").strip().lower()

        # Common frontend aliases
        if selector in ("video", "best", "default"):
            return self.YDL_VIDEO_BEST_SELECTOR
        if selector in ("audio", "bestaudio"):
            return self.YDL_AUDIO_BEST_SELECTOR

        # Dynamic format keys from extension modal, e.g. video-1080p-mp4 or audio-128k-mp3
        video_match = re.match(r'^video-(\d{3,4})p-(mp4|webm|mkv)$', selector)
        if video_match:
            height, ext = video_match.groups()
            return f"bestvideo[height<={height}][ext={ext}]+bestaudio/best[height<={height}]"

        audio_match = re.match(r'^audio-(\d{2,3})k-(mp3|m4a|webm|opus|wav)$', selector)
        if audio_match:
            _, ext = audio_match.groups()
            if ext == 'mp3':
                # yt-dlp selects source audio; conversion handled via postprocessors if configured.
                return self.YDL_AUDIO_BEST_SELECTOR
            return f"bestaudio[ext={ext}]/{self.YDL_AUDIO_BEST_SELECTOR}"

        if selector == "subtitle":
            # Keep compatibility; subtitles are handled separately in future improvements.
            return self.YDL_VIDEO_PROGRESSIVE_SELECTOR

        # If caller already provided an advanced yt-dlp selector, keep it.
        return format_selector or "best"

    def _is_video_request(self, format_selector: str) -> bool:
        """Determine whether a selector requests video content."""
        selector = (format_selector or "best").lower()
        return "audio" not in selector

    def _extract_requested_height(self, format_selector: str) -> int:
        """Extract requested resolution from selector, defaulting to 1080p."""
        selector = (format_selector or "").lower()
        match = re.search(r'(\d{3,4})p', selector)
        if match:
            return int(match.group(1))

        match = re.search(r'height<=\s*(\d{3,4})', selector)
        if match:
            return int(match.group(1))

        return 1080

    def _build_video_fallback_selectors(self, normalized_selector: str) -> List[str]:
        """Build fallback chain that preserves video+audio intent."""
        requested_height = self._extract_requested_height(normalized_selector)
        quality_steps = [requested_height, 1080, 720, 480, 360]

        selectors = [normalized_selector]
        for height in quality_steps:
            selectors.append(f"bestvideo[height<={height}]+bestaudio/best")

        selectors.append(self.YDL_VIDEO_BEST_SELECTOR)
        selectors.append(self.YDL_VIDEO_PROGRESSIVE_SELECTOR)

        # Keep order while removing duplicates.
        return list(dict.fromkeys(selectors))

    def _resolve_downloaded_file(self, save_path: str) -> str:
        """Best-effort resolve for actual output path written by yt-dlp."""
        expanded = os.path.expanduser(save_path)
        if os.path.exists(expanded):
            return expanded

        output_dir = os.path.dirname(expanded) or "."
        base_name = os.path.splitext(os.path.basename(expanded))[0]
        matches = glob(os.path.join(output_dir, f"{base_name}.*"))
        if not matches:
            return expanded

        return max(matches, key=os.path.getmtime)

    def _validate_video_output_streams(self, file_path: str) -> bool:
        """Validate that output contains both video and audio streams."""
        ffprobe_path = shutil.which('ffprobe')
        if not ffprobe_path:
            # ffprobe ships with ffmpeg. If missing, skip validation.
            return True

        cmd = [
            ffprobe_path,
            '-v', 'error',
            '-show_streams',
            '-of', 'json',
            file_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
            if result.returncode != 0:
                return False

            payload = json.loads(result.stdout or "{}")
            streams = payload.get('streams', [])
            has_video = any(stream.get('codec_type') == 'video' for stream in streams)
            has_audio = any(stream.get('codec_type') == 'audio' for stream in streams)
            return has_video and has_audio
        except Exception:
            return False

    def _infer_youtube_extension(self, youtube_format: str, requested_ext: Optional[str] = None) -> str:
        """Infer output extension for generated YouTube filenames."""
        if requested_ext:
            return f".{requested_ext.lstrip('.')}"

        selector = (youtube_format or "best").lower()
        if selector.startswith('audio-') or selector in ('audio', 'bestaudio'):
            return '.mp3'
        return '.mp4'

    def _resolve_ffmpeg_binary(self) -> Optional[str]:
        """Resolve ffmpeg binary path from system or imageio-ffmpeg package."""
        system_ffmpeg = shutil.which('ffmpeg')
        if system_ffmpeg:
            return system_ffmpeg

        if not IMAGEIO_FFMPEG_AVAILABLE:
            return None

        try:
            package_ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
            if package_ffmpeg and os.path.exists(package_ffmpeg):
                return package_ffmpeg
        except Exception:
            return None

        return None

    def _preload_youtube_total(self, download_info: DownloadInfo, total_size: int) -> None:
        """Persist total size ahead of download to stabilize UI progress display."""
        if total_size <= 0:
            return

        download_info.file_size = total_size
        self._repository.update_download(download_info)
    
    def _download_youtube_video(
        self,
        url: str,
        save_path: str,
        format_selector: str = "best",
        parts: int = 1,
        progress_callback: Optional[Callable[[Dict], None]] = None,
        total_size_callback: Optional[Callable[[int], None]] = None,
        cookies_browser: Optional[str] = None,
    ) -> str:
        """Download YouTube video using yt-dlp"""
        if not YT_DLP_AVAILABLE:
            error_msg = "yt-dlp module not found. Please install yt-dlp"
            print(f"❌ Import error: {error_msg}")
            return f"error: {error_msg}"
        
        try:
            # Expand user path (~)
            expanded_save_path = os.path.expanduser(save_path)
            
            # Create download directory if it doesn't exist
            download_dir = os.path.dirname(expanded_save_path)
            if download_dir and not os.path.exists(download_dir):
                os.makedirs(download_dir, exist_ok=True)
            
            normalized_selector = self._normalize_youtube_format_selector(format_selector)
            video_request = self._is_video_request(format_selector)
            ffmpeg_binary = self._resolve_ffmpeg_binary()
            has_ffmpeg = ffmpeg_binary is not None

            if total_size_callback:
                try:
                    size_opts = {
                        'format': normalized_selector,
                        'quiet': True,
                        'skip_download': True,
                        'nocheckcertificate': True,
                    }
                    if cookies_browser and cookies_browser.lower() != 'none':
                        size_opts['cookiesfrombrowser'] = (cookies_browser,)
                    if ffmpeg_binary:
                        size_opts['ffmpeg_location'] = ffmpeg_binary

                    with yt_dlp.YoutubeDL(size_opts) as ydl:
                        metadata = ydl.extract_info(url, download=False)
                    requested_formats = metadata.get('requested_formats') or []
                    total_size = 0
                    for stream_fmt in requested_formats:
                        stream_size = stream_fmt.get('filesize') or stream_fmt.get('filesize_approx') or 0
                        total_size += stream_size

                    if total_size <= 0:
                        total_size = metadata.get('filesize') or metadata.get('filesize_approx') or 0

                    if total_size > 0:
                        total_size_callback(int(total_size))
                except Exception:
                    pass

            if video_request and not has_ffmpeg:
                error_msg = "ffmpeg is required for video downloads. Install dependencies from requirements.txt and retry."
                print(f"❌ yt-dlp error: {error_msg}")
                return f"error: {error_msg}"

            ydl_opts = {
                'format': normalized_selector,
                'outtmpl': expanded_save_path,
                'noplaylist': True,
                'quiet': False,  # Show some output for debugging
                'no_warnings': False,
                'merge_output_format': 'mp4',
                # Use parallel fragment downloading for faster YouTube transfers.
                'concurrent_fragment_downloads': max(1, min(10, int(parts or 1))),
            }
            if cookies_browser and cookies_browser.lower() != 'none':
                ydl_opts['cookiesfrombrowser'] = (cookies_browser,)

            # For true multi-connection downloading, prefer aria2c when available.
            requested_parts = max(1, min(10, int(parts or 1)))
            aria2c_path = shutil.which('aria2c')
            if requested_parts > 1 and aria2c_path:
                ydl_opts['external_downloader'] = 'aria2c'
                ydl_opts['external_downloader_args'] = [
                    '--max-connection-per-server', str(requested_parts),
                    '--split', str(requested_parts),
                    '--min-split-size', '1M',
                    '--file-allocation', 'none',
                    '--summary-interval', '1',
                    '--console-log-level', 'warn',
                ]
            elif requested_parts > 1 and not aria2c_path:
                print("⚠️ aria2c not found. Falling back to yt-dlp fragment concurrency.")
            if ffmpeg_binary:
                ydl_opts['ffmpeg_location'] = ffmpeg_binary
            if progress_callback:
                ydl_opts['progress_hooks'] = [progress_callback]
            
            print(f"📥 Starting YouTube download: {url}")
            print(f"💾 Saving to: {expanded_save_path}")
            print(f"🎬 Format: {format_selector} -> {normalized_selector}")
            print(f"🧩 Parallel fragments: {ydl_opts['concurrent_fragment_downloads']}")
            if ydl_opts.get('external_downloader') == 'aria2c':
                print(f"🚀 External downloader: aria2c ({requested_parts} connections)")

            fallback_selectors = (
                self._build_video_fallback_selectors(normalized_selector)
                if video_request
                else [normalized_selector, self.YDL_AUDIO_BEST_SELECTOR, "best"]
            )

            tried = set()
            last_error = None
            for selector in fallback_selectors:
                if selector in tried:
                    continue
                tried.add(selector)

                ydl_opts['format'] = selector
                try:
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.download([url])
                    final_output_path = self._resolve_downloaded_file(expanded_save_path)
                    if video_request and not self._validate_video_output_streams(final_output_path):
                        print(f"⚠️ yt-dlp output missing video/audio streams: {final_output_path}")
                        last_error = "Downloaded file does not contain both video and audio streams"
                        continue

                    print(f"✅ YouTube download completed: {final_output_path}")
                    return "success"
                except DownloadError as download_error:
                    last_error = str(download_error)
                    print(f"⚠️ yt-dlp failed with format '{selector}': {last_error}")
                    lower_error = last_error.lower()
                    if (
                        "requested format is not available" not in lower_error
                        and "ffmpeg is not installed" not in lower_error
                        and "requested merging of multiple formats" not in lower_error
                    ):
                        break
            
            error_msg = last_error or "Unknown yt-dlp error"
            print(f"❌ yt-dlp error: {error_msg}")
            return f"error: {error_msg}"
                
        except Exception as e:
            error_msg = str(e)
            print(f"❌ yt-dlp error: {error_msg}")
            return f"error: {error_msg}"
    
    # Expose progress tracker signals for UI
    @property
    def progress_tracker(self) -> IProgressTracker:
        """Get the progress tracker for connecting signals"""
        return self._progress_tracker
    
    def add_download(self, url: str, save_path: str, parts: int, **kwargs) -> str:
        """Add a new download to the queue"""
        try:
            is_youtube = self._is_youtube_url(url)
            youtube_format = kwargs.get('format', 'best') if is_youtube else None
            requested_ext = kwargs.get('requested_ext') if is_youtube else None
            auto_start = kwargs.get('auto_start', True)
            
            if is_youtube:
                file_size = 0
                expanded_save_path = os.path.expanduser(save_path)
                save_dir = os.path.dirname(expanded_save_path) or os.path.expanduser('~/Downloads')
                base_name = os.path.basename(expanded_save_path)

                if not base_name:
                    base_name = f"youtube_video_{int(time.time())}"

                name_root, current_ext = os.path.splitext(base_name)
                if current_ext:
                    filename = base_name
                else:
                    inferred_ext = self._infer_youtube_extension(youtube_format, requested_ext)
                    filename = f"{name_root}{inferred_ext}"

                save_path = os.path.join(save_dir, filename)
            else:
                expanded_save_path = os.path.expanduser(save_path)
                if os.path.isdir(expanded_save_path):
                    inferred_name = os.path.basename(url.split('?')[0]) or f"download_{int(time.time())}"
                    save_path = os.path.join(expanded_save_path, inferred_name)
                file_size, filename = self._get_file_info(url, save_path)

            download_id = self._generate_download_id()
            download_info = DownloadInfo(
                id=download_id,
                url=url,
                save_path=save_path,
                filename=filename,
                parts=max(1, min(10, int(parts))) if is_youtube else parts,
                file_size=file_size,
                downloaded=0,
                status=DownloadStatus.QUEUED,
                created_at=datetime.now().isoformat()
            )
            
            if is_youtube:
                download_info.metadata = {
                    'is_youtube': True,
                    'format': youtube_format,
                    'parts': download_info.parts,
                    'format_type': kwargs.get('format_type'),
                    'requested_ext': requested_ext,
                    'original_url': url,
                    'playlist_id': kwargs.get('playlist_id'),
                    'cookies_browser': kwargs.get('cookies_browser')
                }
            
            if self._repository.add_download(download_info):
                self._progress_tracker.update_status(download_id, download_info.status.value)
                
                if is_youtube and auto_start:
                    self._start_youtube_download(download_info)
                
                return download_id
            return ""
            
        except Exception as e:
            print(f"Error adding download: {e}")
            return ""

    def _start_youtube_download(self, download_info: DownloadInfo):
        """Start YouTube download in separate thread"""
        def youtube_download_thread():
            try:
                self._progress_tracker.start_tracking(download_info.id)

                paused_event = threading.Event()
                paused_event.set()
                cancelled_event = threading.Event()
                self._youtube_controls[download_info.id] = {
                    'paused': paused_event,
                    'cancelled': cancelled_event,
                }

                progress_state = {
                    'active_file': None,
                    'active_downloaded': 0.0,
                    'completed_bytes': 0.0,
                    'expected_total': float(download_info.file_size or 0),
                }

                def yt_progress_hook(progress_data: Dict):
                    """Forward yt-dlp progress into our shared tracker/UI model."""
                    # Respect pause/cancel signals for YouTube downloads.
                    while not paused_event.is_set():
                        if cancelled_event.is_set():
                            raise DownloadError("Cancelled")
                        time.sleep(0.2)

                    if cancelled_event.is_set():
                        raise DownloadError("Cancelled")

                    status = progress_data.get('status')

                    # Build expected total once from requested formats metadata.
                    if not progress_state['expected_total']:
                        info_dict = progress_data.get('info_dict') or {}
                        requested_formats = info_dict.get('requested_formats') or []
                        summed_total = 0
                        for stream_fmt in requested_formats:
                            stream_size = stream_fmt.get('filesize') or stream_fmt.get('filesize_approx') or 0
                            summed_total += stream_size

                        if summed_total:
                            progress_state['expected_total'] = float(summed_total)

                    # Fall back to total bytes reported by yt-dlp when format sizes are unavailable.
                    if not progress_state['expected_total']:
                        total_bytes = progress_data.get('total_bytes') or progress_data.get('total_bytes_estimate')
                        if total_bytes:
                            progress_state['expected_total'] = float(total_bytes)

                    current_file = (
                        progress_data.get('tmpfilename')
                        or progress_data.get('filename')
                        or "unknown"
                    )
                    downloaded_bytes = float(progress_data.get('downloaded_bytes') or 0)

                    # Detect switch from one stream file to another and keep cumulative bytes.
                    if progress_state['active_file'] is None:
                        progress_state['active_file'] = current_file
                    elif current_file != progress_state['active_file']:
                        progress_state['completed_bytes'] += progress_state['active_downloaded']
                        progress_state['active_file'] = current_file
                        progress_state['active_downloaded'] = 0.0

                    if status == 'finished':
                        # The current stream finished; fold it into completed bytes once.
                        progress_state['completed_bytes'] += max(
                            downloaded_bytes,
                            progress_state['active_downloaded']
                        )
                        progress_state['active_downloaded'] = 0.0
                    elif status == 'downloading':
                        progress_state['active_downloaded'] = downloaded_bytes

                    speed = float(progress_data.get('speed') or 0)
                    eta = progress_data.get('eta')

                    cumulative_downloaded = progress_state['completed_bytes'] + progress_state['active_downloaded']
                    expected_total = progress_state['expected_total']

                    progress = download_info.progress
                    if expected_total > 0:
                        progress = min(99.0, (cumulative_downloaded / expected_total) * 100.0)
                    elif status == 'finished':
                        progress = 100.0

                    download_info.progress = progress
                    download_info.downloaded = int(cumulative_downloaded)
                    if expected_total > 0:
                        download_info.file_size = int(expected_total)
                    download_info.speed = speed
                    download_info.estimated_time = eta if isinstance(eta, (int, float)) else None

                    self._repository.update_download(download_info)
                    self._progress_tracker.update_progress(
                        download_info.id,
                        download_info.progress,
                        download_info.speed,
                    )

                # Update status to downloading
                download_info.status = DownloadStatus.DOWNLOADING
                self._repository.update_download(download_info)
                self._progress_tracker.update_status(download_info.id, download_info.status.value)
                
                # Get format and cookies_browser from metadata
                format_selector = download_info.metadata.get('format', 'best')
                cookies_browser = download_info.metadata.get('cookies_browser')
                
                # Download using yt-dlp
                result = self._download_youtube_video(
                    download_info.url, 
                    download_info.save_path,
                    format_selector,
                    download_info.parts,
                    yt_progress_hook,
                    lambda size: self._preload_youtube_total(download_info, size),
                    cookies_browser=cookies_browser,
                )

                if cancelled_event.is_set():
                    download_info.status = DownloadStatus.CANCELLED
                    download_info.completed_at = datetime.now().isoformat()
                    download_info.error_message = "Cancelled"
                elif result == "success":
                    final_output_path = self._resolve_downloaded_file(download_info.save_path)

                    download_info.status = DownloadStatus.COMPLETED
                    download_info.completed_at = datetime.now().isoformat()
                    if os.path.exists(final_output_path):
                        final_size = os.path.getsize(final_output_path)
                        download_info.file_size = final_size
                        download_info.downloaded = final_size
                        download_info.save_path = final_output_path
                        download_info.filename = os.path.basename(final_output_path)
                    else:
                        download_info.downloaded = download_info.file_size or 100

                    download_info.progress = 100.0
                    download_info.speed = 0.0
                    download_info.estimated_time = None
                    self._progress_tracker.update_progress(download_info.id, 100, 0)  # Add speed parameter
                else:
                    download_info.status = DownloadStatus.ERROR
                    download_info.completed_at = datetime.now().isoformat()
                    download_info.error_message = result
                    print(f"YouTube download failed: {result}")
                
                self._repository.update_download(download_info)
                self._progress_tracker.update_status(download_info.id, download_info.status.value)
                
            except Exception as e:
                print(f"YouTube download thread error: {e}")
                if download_info.id in self._youtube_controls and self._youtube_controls[download_info.id]['cancelled'].is_set():
                    download_info.status = DownloadStatus.CANCELLED
                    download_info.error_message = "Cancelled"
                else:
                    download_info.status = DownloadStatus.ERROR
                download_info.completed_at = datetime.now().isoformat()
                self._repository.update_download(download_info)
                self._progress_tracker.update_status(download_info.id, download_info.status.value)
            finally:
                if download_info.id in self._youtube_controls:
                    del self._youtube_controls[download_info.id]
                self._progress_tracker.stop_tracking(download_info.id)
        
        # Start download in background thread
        thread = threading.Thread(target=youtube_download_thread)
        thread.daemon = True
        thread.start()
    
    def start_download(self, download_id: str) -> bool:
        """Start a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False
        
        if download_info.status == DownloadStatus.DOWNLOADING:
            return True  # Already downloading
            
        if download_info.status == DownloadStatus.PAUSED:
            return self.resume_download(download_id)
            
        # Check if it is a YouTube download
        is_youtube = False
        if download_info.metadata and download_info.metadata.get('is_youtube'):
            is_youtube = True
        elif self._is_youtube_url(download_info.url):
            is_youtube = True
            
        if is_youtube:
            if download_id in self._youtube_controls:
                return True  # Already active
            # Update status to downloading
            download_info.status = DownloadStatus.DOWNLOADING
            self._repository.update_download(download_info)
            self._start_youtube_download(download_info)
            return True
        
        if self._executor.is_download_active(download_id):
            return True  # Already active
        
        # Update status to downloading
        download_info.status = DownloadStatus.DOWNLOADING
        self._repository.update_download(download_info)
        
        return self._executor.execute_download(download_info)
    
    def pause_download(self, download_id: str) -> bool:
        """Pause a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False

        if download_id in self._youtube_controls:
            self._youtube_controls[download_id]['paused'].clear()
            download_info.status = DownloadStatus.PAUSED
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        
        if self._executor.pause_download(download_id):
            download_info.status = DownloadStatus.PAUSED
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        return False
    
    def resume_download(self, download_id: str) -> bool:
        """Resume a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False

        if download_id in self._youtube_controls:
            self._youtube_controls[download_id]['paused'].set()
            download_info.status = DownloadStatus.DOWNLOADING
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        
        if self._executor.resume_download(download_id):
            download_info.status = DownloadStatus.DOWNLOADING
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        return False
    
    def cancel_download(self, download_id: str) -> bool:
        """Cancel a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False

        if download_id in self._youtube_controls:
            self._youtube_controls[download_id]['cancelled'].set()
            download_info.status = DownloadStatus.CANCELLED
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        
        if self._executor.cancel_download(download_id):
            download_info.status = DownloadStatus.CANCELLED
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        return False
    
    def get_downloads(self) -> List[DownloadInfo]:
        """Get all downloads (active and completed)"""
        return self._repository.get_all_downloads()
    
    def get_download_history(self) -> List[DownloadInfo]:
        """Get download history sorted by creation date"""
        downloads = self._repository.get_all_downloads()
        return sorted(downloads, key=lambda x: x.created_at, reverse=True)
    
    def get_download_by_id(self, download_id: str) -> Optional[DownloadInfo]:
        """Get specific download by ID"""
        return self._repository.get_download(download_id)
    
    def remove_download(self, download_id: str) -> bool:
        """Remove download from history"""
        # Cancel if still downloading
        if self._executor.is_download_active(download_id):
            self.cancel_download(download_id)
        
        return self._repository.remove_download(download_id)
    
    def clear_history(self) -> bool:
        """Clear all download history"""
        # Cancel all active downloads first
        for download in self.get_downloads():
            if self._executor.is_download_active(download.id):
                self.cancel_download(download.id)
        
        # Clear repository
        downloads = self._repository.get_all_downloads()
        for download in downloads:
            self._repository.remove_download(download.id)
        
        return True

    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to remove illegal filesystem characters."""
        invalid_chars = r'[<>:"/\\|?*\x00-\x1f]'
        sanitized = re.sub(invalid_chars, '_', filename)
        sanitized = sanitized.strip().strip('.')
        return sanitized or "video"

    def download_playlist(self, playlist_url: str, save_dir: str, parts: int, format_selector: str = 'best', status_callback: Optional[Callable[[str], None]] = None, cookies_browser: Optional[str] = None) -> str:
        """Extract playlist and download up to 5 videos concurrently in the background"""
        playlist_id = f"playlist_{int(time.time())}"
        cancel_event = threading.Event()
        self._active_playlists[playlist_id] = cancel_event
        
        def worker():
            if not YT_DLP_AVAILABLE:
                if status_callback:
                    status_callback("Error: yt-dlp is not available")
                return
            
            if status_callback:
                status_callback("Fetching playlist videos...")
            
            try:
                # Flat extract entries in playlist
                ydl_opts = {
                    'extract_flat': 'in_playlist',
                    'quiet': True,
                    'skip_download': True,
                    'nocheckcertificate': True,
                }
                if cookies_browser and cookies_browser.lower() != 'none':
                    ydl_opts['cookiesfrombrowser'] = (cookies_browser,)
                
                ffmpeg_path = self._resolve_ffmpeg_binary()
                if ffmpeg_path:
                    ydl_opts['ffmpeg_location'] = ffmpeg_path

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    playlist_info = ydl.extract_info(playlist_url, download=False)
                    
                if not playlist_info or 'entries' not in playlist_info:
                    if status_callback:
                        status_callback("Error: Not a playlist or failed to fetch entries")
                    return
                    
                entries = playlist_info['entries']
                if not entries:
                    if status_callback:
                        status_callback("Error: Playlist is empty")
                    return
                    
                total = len(entries)
                if status_callback:
                    status_callback(f"Found {total} videos. Adding to queue...")
                
                if cancel_event.is_set():
                    if status_callback:
                        status_callback("Playlist download cancelled.")
                    return

                download_ids = []
                for index, entry in enumerate(entries):
                    if cancel_event.is_set():
                        break
                    
                    video_id = entry.get('id')
                    video_title = entry.get('title') or f"video_{index+1}"
                    
                    # Construct URL
                    video_url = entry.get('url')
                    if video_url and not video_url.startswith('http'):
                        if len(video_url) == 11:
                            video_url = f"https://www.youtube.com/watch?v={video_url}"
                        else:
                            video_url = f"https://www.youtube.com/watch?v={video_id}"
                    elif not video_url:
                        video_url = f"https://www.youtube.com/watch?v={video_id}"
                        
                    # Keeps the original name (sanitized for illegal chars)
                    safe_title = self._sanitize_filename(video_title)
                    inferred_ext = self._infer_youtube_extension(format_selector)
                    filename = f"{safe_title}{inferred_ext}"
                    save_path = os.path.join(save_dir, filename)
                    
                    # Add download but don't auto_start
                    download_id = self.add_download(
                        url=video_url,
                        save_path=save_path,
                        parts=parts,
                        auto_start=False,
                        format=format_selector,
                        playlist_id=playlist_id,
                        cookies_browser=cookies_browser
                    )
                    if download_id:
                        download_ids.append(download_id)
                
                if cancel_event.is_set():
                    # Clean up added downloads
                    for did in download_ids:
                        self.remove_download(did)
                    if status_callback:
                        status_callback("Playlist download cancelled.")
                    return

                if not download_ids:
                    if status_callback:
                        status_callback("Error: Failed to queue videos")
                    return

                if status_callback:
                    status_callback(f"Queued {len(download_ids)} videos. Downloading (max 5 active)...")

                active_downloads = []
                remaining_ids = list(download_ids)
                completed_count = 0
                
                while remaining_ids or active_downloads:
                    if cancel_event.is_set():
                        break

                    # 1. Prune finished/failed/cancelled active downloads
                    current_active = []
                    for did in active_downloads:
                        info = self.get_download_by_id(did)
                        if info:
                            if info.status in (DownloadStatus.DOWNLOADING, DownloadStatus.QUEUED, DownloadStatus.PAUSED):
                                current_active.append(did)
                            elif info.status in (DownloadStatus.COMPLETED, DownloadStatus.CANCELLED, DownloadStatus.ERROR):
                                completed_count += 1
                                if status_callback:
                                    status_callback(f"Downloaded {completed_count} of {total} (max 5 active)...")
                        else:
                            completed_count += 1

                    active_downloads = current_active

                    # 2. Start more downloads up to 5 concurrent
                    while len(active_downloads) < 5 and remaining_ids:
                        if cancel_event.is_set():
                            break
                        next_did = remaining_ids.pop(0)
                        self.start_download(next_did)
                        active_downloads.append(next_did)
                        time.sleep(0.5)

                    time.sleep(1)

                if cancel_event.is_set():
                    # Cancel all downloads in this playlist
                    for did in download_ids:
                        info = self.get_download_by_id(did)
                        if info and info.status in (DownloadStatus.DOWNLOADING, DownloadStatus.QUEUED, DownloadStatus.PAUSED):
                            self.cancel_download(did)
                    if status_callback:
                        status_callback("Playlist download cancelled.")
                else:
                    if status_callback:
                        status_callback("Playlist download completed!")
                        
            except Exception as e:
                if status_callback:
                    status_callback(f"Error: {str(e)}")
            finally:
                if playlist_id in self._active_playlists:
                    del self._active_playlists[playlist_id]

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return playlist_id

    def cancel_playlist(self, playlist_id: str) -> bool:
        """Cancel a running playlist download by setting its cancel event"""
        if playlist_id in self._active_playlists:
            self._active_playlists[playlist_id].set()
            return True
        return False
