"""
Download Progress Tracking Interface and Implementation
Follows Single Responsibility Principle - only handles progress tracking
"""
from abc import ABC, abstractmethod
from typing import Callable, Dict, Optional
from PyQt5.QtCore import QObject, pyqtSignal

class IProgressTracker(ABC):
    """Interface for tracking download progress"""
    
    @abstractmethod
    def start_tracking(self, download_id: str) -> None:
        """Start tracking progress for a download"""
        pass
    
    @abstractmethod
    def update_progress(self, download_id: str, progress: float, speed: float) -> None:
        """Update progress for a download"""
        pass
    
    @abstractmethod
    def update_status(self, download_id: str, status: str) -> None:
        """Update status for a download"""
        pass
    
    @abstractmethod
    def stop_tracking(self, download_id: str) -> None:
        """Stop tracking progress for a download"""
        pass

class QtSignalEmitter(QObject):
    """Separate QObject for signal emission to avoid metaclass conflicts"""
    # Qt signals for UI updates
    progress_updated = pyqtSignal(str, float, float)  # download_id, progress, speed
    status_changed = pyqtSignal(str, str)             # download_id, status

class QtProgressTracker(IProgressTracker):
    """Qt-based progress tracker that emits signals"""
    
    def __init__(self):
        self.signals = QtSignalEmitter()
        self._active_tracks: Dict[str, bool] = {}
    
    @property
    def progress_updated(self):
        """Access to progress signal"""
        return self.signals.progress_updated
    
    @property 
    def status_changed(self):
        """Access to status signal"""
        return self.signals.status_changed
    
    def start_tracking(self, download_id: str) -> None:
        """Start tracking progress for a download"""
        self._active_tracks[download_id] = True
    
    def update_progress(self, download_id: str, progress: float, speed: float) -> None:
        """Update progress for a download"""
        if download_id in self._active_tracks and self._active_tracks[download_id]:
            self.signals.progress_updated.emit(download_id, progress, speed)
    
    def update_status(self, download_id: str, status: str) -> None:
        """Update status for a download"""
        if download_id in self._active_tracks:
            self.signals.status_changed.emit(download_id, status)
    
    def stop_tracking(self, download_id: str) -> None:
        """Stop tracking progress for a download"""
        if download_id in self._active_tracks:
            del self._active_tracks[download_id]

class CallbackProgressTracker(IProgressTracker):
    """Callback-based progress tracker for non-Qt applications"""
    
    def __init__(self):
        self._progress_callbacks: Dict[str, Callable] = {}
        self._status_callbacks: Dict[str, Callable] = {}
    
    def set_progress_callback(self, download_id: str, callback: Callable[[str, float, float], None]):
        """Set progress callback for a download"""
        self._progress_callbacks[download_id] = callback
    
    def set_status_callback(self, download_id: str, callback: Callable[[str, str], None]):
        """Set status callback for a download"""
        self._status_callbacks[download_id] = callback
    
    def start_tracking(self, download_id: str) -> None:
        """Start tracking - callbacks should be set before this"""
        pass
    
    def update_progress(self, download_id: str, progress: float, speed: float) -> None:
        """Update progress for a download"""
        if download_id in self._progress_callbacks:
            self._progress_callbacks[download_id](download_id, progress, speed)
    
    def update_status(self, download_id: str, status: str) -> None:
        """Update status for a download"""
        if download_id in self._status_callbacks:
            self._status_callbacks[download_id](download_id, status)
    
    def stop_tracking(self, download_id: str) -> None:
        """Stop tracking progress for a download"""
        if download_id in self._progress_callbacks:
            del self._progress_callbacks[download_id]
        if download_id in self._status_callbacks:
            del self._status_callbacks[download_id]
