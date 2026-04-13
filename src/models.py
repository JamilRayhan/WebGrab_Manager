"""
Data models for the IDM Download Manager
Shared between all components to avoid circular imports
"""
from enum import Enum
from typing import Optional
from dataclasses import dataclass

class DownloadStatus(Enum):
    QUEUED = "queued"
    DOWNLOADING = "downloading"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ERROR = "error"

@dataclass
class DownloadInfo:
    id: str
    url: str
    save_path: str
    filename: str
    parts: int
    file_size: int
    downloaded: int
    status: DownloadStatus
    created_at: str
    completed_at: Optional[str] = None
    progress: float = 0.0
    speed: float = 0.0
    estimated_time: Optional[float] = None  # seconds
    error_message: Optional[str] = None
    metadata: Optional[dict] = None  # For YouTube and other special downloads
