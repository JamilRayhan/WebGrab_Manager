from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QProgressBar, QFileDialog, QSpinBox, QTableWidget, QTableWidgetItem,
    QTabWidget, QHeaderView, QMessageBox, QComboBox, QTextEdit, QSplitter,
    QAbstractItemView, QMenu, QGroupBox
)
from PyQt5.QtCore import pyqtSignal, Qt, QSize, QTimer
from PyQt5.QtGui import QIcon
import os
from models import DownloadStatus, DownloadInfo
from progress_tracker import QtProgressTracker
from config import ConfigManager

class IDMUI(QWidget):
    download_requested = pyqtSignal(str, str, int)
    playlist_status_signal = pyqtSignal(str)
    
    def __init__(self, download_manager):
        super().__init__()
        self.download_manager = download_manager
        self.current_download_id = None
        self.current_playlist_id = None
        self.config_manager = ConfigManager()
        
        # Connect signals from the Qt progress tracker
        progress_tracker = self.download_manager.progress_tracker
        if isinstance(progress_tracker, QtProgressTracker):
            progress_tracker.progress_updated.connect(self.update_download_progress)
            progress_tracker.status_changed.connect(self.update_download_status)
        
        # Connect playlist status signal
        self.playlist_status_signal.connect(self.update_playlist_status)
        
        # Timer for refreshing the download table
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_downloads)
        self.refresh_timer.timeout.connect(self.refresh_history)
        self.refresh_timer.start(1000)  # Refresh every second
        
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle('Internet Download Manager')
        self.setGeometry(100, 100, 900, 700)
        
        # Create main layout
        main_layout = QVBoxLayout()
        
        # Create tabs
        self.tabs = QTabWidget()
        
        # Add Download tab
        self.add_download_tab = self.create_add_download_tab()
        self.tabs.addTab(self.add_download_tab, "Add Download")
        
        # Downloads tab
        self.downloads_tab = self.create_downloads_tab()
        self.tabs.addTab(self.downloads_tab, "Downloads")
        
        # History tab
        self.history_tab = self.create_history_tab()
        self.tabs.addTab(self.history_tab, "History")
        
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)
        
        # Load initial data
        self.refresh_downloads()
        self.refresh_history()
    
    def create_add_download_tab(self):
        """Create the add download tab"""
        tab = QWidget()
        main_layout = QVBoxLayout()
        
        # --- Single Download Group Box ---
        single_group = QGroupBox("Download Single File / Video")
        single_layout = QVBoxLayout()
        
        # URL input
        url_layout = QHBoxLayout()
        url_label = QLabel('URL:')
        self.url_input = QLineEdit()
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)
        single_layout.addLayout(url_layout)
        
        # Path input
        path_layout = QHBoxLayout()
        path_label = QLabel('Save to:')
        self.path_input = QLineEdit()
        self.path_input.setText(self.config_manager.get_download_folder())
        self.browse_btn = QPushButton('Browse')
        self.browse_btn.clicked.connect(self.browse_file)
        path_layout.addWidget(path_label)
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(self.browse_btn)
        single_layout.addLayout(path_layout)
        
        # Parts input
        parts_layout = QHBoxLayout()
        parts_label = QLabel('Parts:')
        self.parts_input = QSpinBox()
        self.parts_input.setMinimum(1)
        self.parts_input.setMaximum(10)
        self.parts_input.setValue(6)
        parts_layout.addWidget(parts_label)
        parts_layout.addWidget(self.parts_input)
        single_layout.addLayout(parts_layout)
        
        # Cookies Browser input
        cookies_layout = QHBoxLayout()
        cookies_label = QLabel('Cookies Browser:')
        self.cookies_input = QComboBox()
        self.cookies_input.addItems(["None", "chrome", "firefox", "brave", "edge", "opera", "safari"])
        cookies_layout.addWidget(cookies_label)
        cookies_layout.addWidget(self.cookies_input)
        single_layout.addLayout(cookies_layout)
        
        # Add to queue button
        self.add_download_btn = QPushButton('Add to Queue')
        self.add_download_btn.clicked.connect(self.add_download)
        single_layout.addWidget(self.add_download_btn)
        
        single_group.setLayout(single_layout)
        main_layout.addWidget(single_group)
        
        # --- Playlist Download Group Box ---
        playlist_group = QGroupBox("Download Playlist (YouTube / Video)")
        playlist_layout = QVBoxLayout()
        
        # Playlist URL input
        p_url_layout = QHBoxLayout()
        p_url_label = QLabel('Playlist URL:')
        self.playlist_url_input = QLineEdit()
        p_url_layout.addWidget(p_url_label)
        p_url_layout.addWidget(self.playlist_url_input)
        playlist_layout.addLayout(p_url_layout)
        
        # Playlist Save path input
        p_path_layout = QHBoxLayout()
        p_path_label = QLabel('Save Directory:')
        self.playlist_path_input = QLineEdit()
        self.playlist_path_input.setText(self.config_manager.get_download_folder())
        self.playlist_browse_btn = QPushButton('Browse')
        self.playlist_browse_btn.clicked.connect(self.browse_playlist_directory)
        p_path_layout.addWidget(p_path_label)
        p_path_layout.addWidget(self.playlist_path_input)
        p_path_layout.addWidget(self.playlist_browse_btn)
        playlist_layout.addLayout(p_path_layout)
        
        # Format selector dropdown
        p_format_layout = QHBoxLayout()
        p_format_label = QLabel('Video Format:')
        self.playlist_format_input = QComboBox()
        self.playlist_format_input.addItems([
            "best",
            "video-1080p-mp4",
            "video-720p-mp4",
            "video-480p-mp4",
            "audio"
        ])
        p_format_layout.addWidget(p_format_label)
        p_format_layout.addWidget(self.playlist_format_input)
        playlist_layout.addLayout(p_format_layout)
        
        # Playlist Cookies Browser dropdown
        p_cookies_layout = QHBoxLayout()
        p_cookies_label = QLabel('Cookies Browser:')
        self.playlist_cookies_input = QComboBox()
        self.playlist_cookies_input.addItems(["None", "chrome", "firefox", "brave", "edge", "opera", "safari"])
        p_cookies_layout.addWidget(p_cookies_label)
        p_cookies_layout.addWidget(self.playlist_cookies_input)
        playlist_layout.addLayout(p_cookies_layout)
        
        # Status display
        self.playlist_status_label = QLabel("Ready")
        self.playlist_status_label.setStyleSheet("color: gray;")
        playlist_layout.addWidget(self.playlist_status_label)
        
        # Playlist download & cancel buttons
        p_btns_layout = QHBoxLayout()
        self.playlist_download_btn = QPushButton('Download Playlist')
        self.playlist_download_btn.clicked.connect(self.download_playlist)
        self.playlist_cancel_btn = QPushButton('Cancel Active Playlist')
        self.playlist_cancel_btn.clicked.connect(self.cancel_playlist)
        self.playlist_cancel_btn.setEnabled(False)
        p_btns_layout.addWidget(self.playlist_download_btn)
        p_btns_layout.addWidget(self.playlist_cancel_btn)
        playlist_layout.addLayout(p_btns_layout)
        
        playlist_group.setLayout(playlist_layout)
        main_layout.addWidget(playlist_group)
        
        # Set icons
        icon_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icons')
        self.browse_btn.setIcon(QIcon(os.path.join(icon_dir, 'folder.png')))
        self.playlist_browse_btn.setIcon(QIcon(os.path.join(icon_dir, 'folder.png')))
        self.add_download_btn.setIcon(QIcon(os.path.join(icon_dir, 'download.png')))
        self.playlist_download_btn.setIcon(QIcon(os.path.join(icon_dir, 'download.png')))
        self.playlist_cancel_btn.setIcon(QIcon(os.path.join(icon_dir, 'stop.png')))
        
        # Set icon sizes
        for btn in [self.browse_btn, self.playlist_browse_btn, self.add_download_btn, self.playlist_download_btn, self.playlist_cancel_btn]:
            btn.setIconSize(QSize(24, 24))
        
        # Add spacer
        main_layout.addStretch()
        
        tab.setLayout(main_layout)
        return tab
    
    def create_downloads_tab(self):
        """Create the downloads management tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Control buttons
        btn_layout = QHBoxLayout()
        self.start_all_btn = QPushButton('Start All')
        self.pause_all_btn = QPushButton('Pause All')
        self.cancel_selected_btn = QPushButton('Cancel Selected')
        self.clear_completed_btn = QPushButton('Clear Completed')
        
        self.start_all_btn.clicked.connect(self.start_all_downloads)
        self.pause_all_btn.clicked.connect(self.pause_all_downloads)
        self.cancel_selected_btn.clicked.connect(self.cancel_selected_downloads)
        self.clear_completed_btn.clicked.connect(self.clear_completed_downloads)
        
        btn_layout.addWidget(self.start_all_btn)
        btn_layout.addWidget(self.pause_all_btn)
        btn_layout.addWidget(self.cancel_selected_btn)
        btn_layout.addWidget(self.clear_completed_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Downloads table
        self.downloads_table = QTableWidget()
        self.downloads_table.setColumnCount(8)
        self.downloads_table.setHorizontalHeaderLabels([
            'Filename', 'Status', 'Progress', 'Speed', 'Size', 'ETA', 'URL', 'Actions'
        ])
        
        # Configure table
        self.downloads_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.downloads_table.setAlternatingRowColors(True)
        self.downloads_table.horizontalHeader().setStretchLastSection(True)
        self.downloads_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.downloads_table.customContextMenuRequested.connect(self.show_download_context_menu)
        
        # Set column widths
        header = self.downloads_table.horizontalHeader()
        header.resizeSection(0, 200)  # Filename
        header.resizeSection(1, 100)  # Status
        header.resizeSection(2, 100)  # Progress
        header.resizeSection(3, 100)  # Speed
        header.resizeSection(4, 100)  # Size
        header.resizeSection(5, 100)  # ETA
        header.resizeSection(6, 250)  # URL
        
        layout.addWidget(self.downloads_table)
        
        # Set icons
        icon_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icons')
        self.start_all_btn.setIcon(QIcon(os.path.join(icon_dir, 'play.png')))
        self.pause_all_btn.setIcon(QIcon(os.path.join(icon_dir, 'pause.png')))
        self.cancel_selected_btn.setIcon(QIcon(os.path.join(icon_dir, 'stop.png')))
        
        # Set icon sizes
        for btn in [self.start_all_btn, self.pause_all_btn, self.cancel_selected_btn, self.clear_completed_btn]:
            btn.setIconSize(QSize(16, 16))
        
        tab.setLayout(layout)
        return tab
    
    def create_history_tab(self):
        """Create the history tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # History controls
        history_btn_layout = QHBoxLayout()
        self.clear_history_btn = QPushButton('Clear History')
        self.clear_history_btn.clicked.connect(self.clear_history)
        history_btn_layout.addWidget(self.clear_history_btn)
        history_btn_layout.addStretch()
        
        layout.addLayout(history_btn_layout)
        
        # History table
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            'Filename', 'Status', 'Size', 'Created', 'Completed', 'URL', 'Path'
        ])
        
        # Configure history table
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.horizontalHeader().setStretchLastSection(True)
        self.history_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.history_table.customContextMenuRequested.connect(self.show_history_context_menu)
        
        # Set column widths
        header = self.history_table.horizontalHeader()
        header.resizeSection(0, 200)  # Filename
        header.resizeSection(1, 100)  # Status
        header.resizeSection(2, 100)  # Size
        header.resizeSection(3, 150)  # Created
        header.resizeSection(4, 150)  # Completed
        header.resizeSection(5, 250)  # URL
        
        layout.addWidget(self.history_table)
        
        tab.setLayout(layout)
        return tab
    
    def browse_file(self):
        start_dir = self.path_input.text().strip() or self.config_manager.get_download_folder()
        if not os.path.isdir(start_dir):
            start_dir = os.path.dirname(start_dir) or self.config_manager.get_download_folder()

        path = QFileDialog.getExistingDirectory(self, 'Select Download Folder', start_dir)
        if path:
            self.path_input.setText(path)
            # Save the selected folder as default
            self.config_manager.set_download_folder(path)

    def browse_playlist_directory(self):
        start_dir = self.playlist_path_input.text().strip() or self.config_manager.get_download_folder()
        if not os.path.isdir(start_dir):
            start_dir = os.path.dirname(start_dir) or self.config_manager.get_download_folder()

        path = QFileDialog.getExistingDirectory(self, 'Select Save Directory', start_dir)
        if path:
            self.playlist_path_input.setText(path)
            self.config_manager.set_download_folder(path)

    def update_playlist_status(self, text):
        self.playlist_status_label.setText(text)
        if text.startswith("Error") or text.endswith("completed!") or text.endswith("cancelled."):
            self.playlist_download_btn.setEnabled(True)
            self.playlist_cancel_btn.setEnabled(False)
            self.playlist_status_label.setStyleSheet("color: red;" if "Error" in text else "color: green;")
        elif "Downloading" in text or "Fetching" in text or "Adding" in text or "Queued" in text:
            self.playlist_download_btn.setEnabled(False)
            self.playlist_cancel_btn.setEnabled(True)
            self.playlist_status_label.setStyleSheet("color: blue;")

    def download_playlist(self):
        url = self.playlist_url_input.text().strip()
        save_dir = self.playlist_path_input.text().strip()
        format_selector = self.playlist_format_input.currentText()
        parts = self.parts_input.value()
        cookies_browser = self.playlist_cookies_input.currentText()
        
        if not url:
            QMessageBox.warning(self, 'Warning', 'Please enter a valid playlist URL')
            return
            
        if not save_dir or not os.path.exists(save_dir):
            QMessageBox.warning(self, 'Warning', 'Please enter/select a valid save directory')
            return
            
        self.playlist_download_btn.setEnabled(False)
        self.playlist_cancel_btn.setEnabled(True)
        
        self.current_playlist_id = self.download_manager.download_playlist(
            playlist_url=url,
            save_dir=save_dir,
            parts=parts,
            format_selector=format_selector,
            status_callback=self.playlist_status_signal.emit,
            cookies_browser=cookies_browser
        )
        
        self.tabs.setCurrentIndex(1)

    def cancel_playlist(self):
        if self.current_playlist_id:
            reply = QMessageBox.question(
                self, 'Cancel Playlist',
                'Are you sure you want to cancel the active playlist download?',
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.download_manager.cancel_playlist(self.current_playlist_id)
                self.playlist_cancel_btn.setEnabled(False)
                self.playlist_status_label.setText("Cancelling playlist download...")

    def add_download(self):
        """Add a download to the queue"""
        url = self.url_input.text().strip()
        path = self.path_input.text().strip()
        parts = self.parts_input.value()
        cookies_browser = self.cookies_input.currentText()
        
        if not url:
            QMessageBox.warning(self, 'Warning', 'Please enter a valid URL')
            return
        
        if not path:
            QMessageBox.warning(self, 'Warning', 'Please enter a valid save path')
            return
        
        try:
            download_id = self.download_manager.add_download(url, path, parts, cookies_browser=cookies_browser)
            if download_id:
                QMessageBox.information(self, 'Success', f'Download added to queue!\nID: {download_id}')
                # Clear form
                self.url_input.clear()
                # Auto-start the download
                self.download_manager.start_download(download_id)
                # Switch to downloads tab
                self.tabs.setCurrentIndex(1)
            else:
                QMessageBox.critical(self, 'Error', 'Failed to add download')
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to add download: {str(e)}')
    
    def refresh_downloads(self):
        """Refresh the downloads table"""
        downloads = self.download_manager.get_downloads()
        active_downloads = [d for d in downloads if d.status not in [DownloadStatus.COMPLETED, DownloadStatus.CANCELLED, DownloadStatus.ERROR]]
        
        self.downloads_table.setRowCount(len(active_downloads))
        
        for row, download in enumerate(active_downloads):
            # Filename
            self.downloads_table.setItem(row, 0, QTableWidgetItem(download.filename))
            
            # Status
            status_item = QTableWidgetItem(download.status.value.title())
            if download.status == DownloadStatus.DOWNLOADING:
                status_item.setBackground(Qt.green)
            elif download.status == DownloadStatus.PAUSED:
                status_item.setBackground(Qt.yellow)
            elif download.status == DownloadStatus.ERROR:
                status_item.setBackground(Qt.red)
            self.downloads_table.setItem(row, 1, status_item)
            
            # Progress
            progress_text = f"{download.progress:.1f}%"
            self.downloads_table.setItem(row, 2, QTableWidgetItem(progress_text))
            
            # Speed
            speed_text = self.format_speed(download.speed)
            self.downloads_table.setItem(row, 3, QTableWidgetItem(speed_text))
            
            # Size
            size_text = self.format_size(download.file_size)
            self.downloads_table.setItem(row, 4, QTableWidgetItem(size_text))
            
            # ETA
            eta_text = self.format_time(download.estimated_time) if download.estimated_time else "N/A"
            self.downloads_table.setItem(row, 5, QTableWidgetItem(eta_text))
            
            # URL
            self.downloads_table.setItem(row, 6, QTableWidgetItem(download.url))
            
            # Actions
            actions_btn = QPushButton('Actions')
            actions_btn.clicked.connect(lambda checked, did=download.id: self.show_download_actions(did))
            self.downloads_table.setCellWidget(row, 7, actions_btn)
    
    def refresh_history(self):
        """Refresh the history table"""
        history = self.download_manager.get_download_history()
        
        self.history_table.setRowCount(len(history))
        
        for row, download in enumerate(history):
            # Filename
            self.history_table.setItem(row, 0, QTableWidgetItem(download.filename))
            
            # Status
            status_item = QTableWidgetItem(download.status.value.title())
            if download.status == DownloadStatus.COMPLETED:
                status_item.setBackground(Qt.green)
            elif download.status == DownloadStatus.ERROR:
                status_item.setBackground(Qt.red)
            elif download.status == DownloadStatus.CANCELLED:
                status_item.setBackground(Qt.gray)
            self.history_table.setItem(row, 1, status_item)
            
            # Size
            size_text = self.format_size(download.file_size)
            self.history_table.setItem(row, 2, QTableWidgetItem(size_text))
            
            # Created
            created_text = self.format_datetime(download.created_at)
            self.history_table.setItem(row, 3, QTableWidgetItem(created_text))
            
            # Completed
            completed_text = self.format_datetime(download.completed_at) if download.completed_at else "N/A"
            self.history_table.setItem(row, 4, QTableWidgetItem(completed_text))
            
            # URL
            self.history_table.setItem(row, 5, QTableWidgetItem(download.url))
            
            # Path
            self.history_table.setItem(row, 6, QTableWidgetItem(download.save_path))
    
    def update_download_progress(self, download_id, progress, speed):
        """Update progress for a specific download"""
        self.refresh_downloads()  # Simple approach - refresh all
    
    def update_download_status(self, download_id, status):
        """Update status for a specific download"""
        self.refresh_downloads()
        self.refresh_history()
    
    def start_all_downloads(self):
        """Start all queued downloads"""
        downloads = self.download_manager.get_downloads()
        for download in downloads:
            if download.status == DownloadStatus.QUEUED:
                self.download_manager.start_download(download.id)
    
    def pause_all_downloads(self):
        """Pause all active downloads"""
        downloads = self.download_manager.get_downloads()
        for download in downloads:
            if download.status == DownloadStatus.DOWNLOADING:
                self.download_manager.pause_download(download.id)
    
    def cancel_selected_downloads(self):
        """Cancel selected downloads"""
        selected_rows = set()
        for item in self.downloads_table.selectedItems():
            selected_rows.add(item.row())
        
        if not selected_rows:
            QMessageBox.information(self, 'Info', 'Please select downloads to cancel')
            return
        
        downloads = self.download_manager.get_downloads()
        active_downloads = [d for d in downloads if d.status not in [DownloadStatus.COMPLETED, DownloadStatus.CANCELLED, DownloadStatus.ERROR]]
        
        for row in selected_rows:
            if row < len(active_downloads):
                download_id = active_downloads[row].id
                self.download_manager.cancel_download(download_id)
    
    def clear_completed_downloads(self):
        """Clear completed downloads from the list"""
        downloads = self.download_manager.get_downloads()
        completed_downloads = [d for d in downloads if d.status in [DownloadStatus.COMPLETED, DownloadStatus.CANCELLED, DownloadStatus.ERROR]]
        
        for download in completed_downloads:
            self.download_manager.remove_download(download.id)
    
    def clear_history(self):
        """Clear download history"""
        reply = QMessageBox.question(self, 'Clear History', 
                                   'Are you sure you want to clear all download history?',
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.download_manager.clear_history()
            self.refresh_history()
    
    def show_download_context_menu(self, position):
        """Show context menu for downloads table"""
        if self.downloads_table.itemAt(position) is None:
            return
        
        menu = QMenu()
        start_action = menu.addAction('Start')
        pause_action = menu.addAction('Pause')
        cancel_action = menu.addAction('Cancel')
        remove_action = menu.addAction('Remove')
        
        action = menu.exec_(self.downloads_table.mapToGlobal(position))
        
        row = self.downloads_table.currentRow()
        if row >= 0:
            downloads = self.download_manager.get_downloads()
            active_downloads = [d for d in downloads if d.status not in [DownloadStatus.COMPLETED, DownloadStatus.CANCELLED, DownloadStatus.ERROR]]
            
            if row < len(active_downloads):
                download_id = active_downloads[row].id
                
                if action == start_action:
                    self.download_manager.start_download(download_id)
                elif action == pause_action:
                    self.download_manager.pause_download(download_id)
                elif action == cancel_action:
                    self.download_manager.cancel_download(download_id)
                elif action == remove_action:
                    self.download_manager.remove_download(download_id)
    
    def show_history_context_menu(self, position):
        """Show context menu for history table"""
        if self.history_table.itemAt(position) is None:
            return
        
        menu = QMenu()
        remove_action = menu.addAction('Remove from history')
        open_folder_action = menu.addAction('Open containing folder')
        
        action = menu.exec_(self.history_table.mapToGlobal(position))
        
        row = self.history_table.currentRow()
        if row >= 0:
            history = self.download_manager.get_download_history()
            if row < len(history):
                download = history[row]
                
                if action == remove_action:
                    self.download_manager.remove_download(download.id)
                    self.refresh_history()
                elif action == open_folder_action:
                    folder_path = os.path.dirname(download.save_path)
                    if os.path.exists(folder_path):
                        os.system(f'xdg-open "{folder_path}"')
    
    def show_download_actions(self, download_id):
        """Show actions for a specific download"""
        download = self.download_manager.get_download_by_id(download_id)
        if not download:
            return
        
        menu = QMenu()
        
        if download.status == DownloadStatus.QUEUED:
            menu.addAction('Start', lambda: self.download_manager.start_download(download_id))
        elif download.status == DownloadStatus.DOWNLOADING:
            menu.addAction('Pause', lambda: self.download_manager.pause_download(download_id))
        elif download.status == DownloadStatus.PAUSED:
            menu.addAction('Resume', lambda: self.download_manager.resume_download(download_id))
        
        menu.addAction('Cancel', lambda: self.download_manager.cancel_download(download_id))
        menu.addAction('Remove', lambda: self.download_manager.remove_download(download_id))
        
        menu.exec_(self.sender().mapToGlobal(self.sender().rect().bottomLeft()))
    
    def format_size(self, size_bytes):
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0 B"
        
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        unit_index = 0
        size = float(size_bytes)
        
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        return f"{size:.1f} {units[unit_index]}"
    
    def format_speed(self, speed_bps):
        """Format download speed in human readable format"""
        if speed_bps == 0:
            return "0 B/s"
        
        units = ['B/s', 'KB/s', 'MB/s', 'GB/s']
        unit_index = 0
        speed = float(speed_bps)
        
        while speed >= 1024 and unit_index < len(units) - 1:
            speed /= 1024
            unit_index += 1
        
        return f"{speed:.1f} {units[unit_index]}"
    
    def format_time(self, seconds):
        """Format time in human readable format"""
        if seconds is None or seconds <= 0:
            return "N/A"
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
    
    def format_datetime(self, iso_string):
        """Format ISO datetime string"""
        if not iso_string:
            return "N/A"
        
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(iso_string)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return iso_string
