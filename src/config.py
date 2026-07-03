"""
Configuration management for the IDM application
"""
import os
import json
from pathlib import Path
from typing import Optional


class ConfigManager:
    """Manages application-wide configuration including download folder"""
    
    CONFIG_FILE = Path.home() / '.idm_config.json'
    DEFAULT_DOWNLOAD_FOLDER = Path.home() / 'Downloads'
    
    _instance = None
    _config = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance
    
    @classmethod
    def _load_config(cls):
        """Load configuration from file or use defaults"""
        if cls.CONFIG_FILE.exists():
            try:
                with open(cls.CONFIG_FILE, 'r') as f:
                    cls._config = json.load(f)
            except Exception as e:
                print(f"Warning: Failed to load config file: {e}")
                cls._config = {}
        
        # Ensure defaults exist
        if 'download_folder' not in cls._config:
            cls._config['download_folder'] = str(cls.DEFAULT_DOWNLOAD_FOLDER)
    
    @classmethod
    def get_download_folder(cls) -> str:
        """Get the configured download folder"""
        instance = cls()
        folder = cls._config.get('download_folder', str(cls.DEFAULT_DOWNLOAD_FOLDER))
        return os.path.expanduser(folder)
    
    @classmethod
    def set_download_folder(cls, folder: str) -> bool:
        """Set the download folder and persist to file"""
        try:
            folder = os.path.expanduser(folder)
            if not os.path.isdir(folder):
                os.makedirs(folder, exist_ok=True)
            
            cls._config['download_folder'] = folder
            
            # Save to file
            cls.CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(cls.CONFIG_FILE, 'w') as f:
                json.dump(cls._config, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error: Failed to set download folder: {e}")
            return False
    
    @classmethod
    def reset(cls):
        """Reset singleton instance (for testing)"""
        cls._instance = None
        cls._config = {}
