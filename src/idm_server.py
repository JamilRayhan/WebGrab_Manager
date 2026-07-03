from flask import Flask, request, jsonify
import os
import threading
from flask_cors import CORS
from config import ConfigManager

class IDMServer:
    def __init__(self, download_manager):
        self.app = Flask(__name__)
        self.download_manager = download_manager
        self.config_manager = ConfigManager()
        CORS(self.app)
        self.setup_routes()
    
    def setup_routes(self):
        @self.app.route('/download', methods=['POST'])
        def add_download():
            """Add a new download to the queue"""
            data = request.get_json(force=True)
            url = data.get('url')
            default_folder = self.config_manager.get_download_folder()
            save_path = data.get('save_path', os.path.join(default_folder, os.path.basename(url.split('?')[0])))
            parts = int(data.get('parts', 6))
            
            # YouTube-specific parameters
            is_youtube = data.get('youtube', False) or data.get('isYoutube', False)
            youtube_format = data.get('format', 'best')
            youtube_format_type = data.get('formatType')
            youtube_requested_ext = data.get('requestedExt')
            cookies_browser = data.get('cookies_browser') or data.get('cookiesBrowser')
            print(f"🔎 /download payload parts={parts}, youtube={is_youtube}, format={youtube_format}, cookies={cookies_browser}")
            
            if not url:
                return jsonify({'error': 'URL is required'}), 400
            
            try:
                # Prepare additional kwargs for YouTube downloads
                kwargs = {}
                if is_youtube or 'youtube.com' in url or 'youtu.be' in url:
                    kwargs['format'] = youtube_format
                    kwargs['format_type'] = youtube_format_type
                    kwargs['requested_ext'] = youtube_requested_ext
                    kwargs['cookies_browser'] = cookies_browser
                
                download_id = self.download_manager.add_download(url, save_path, parts, **kwargs)
                if download_id:
                    # For regular downloads, auto-start. YouTube downloads start automatically in add_download
                    if not (is_youtube or 'youtube.com' in url or 'youtu.be' in url):
                        threading.Thread(target=self.download_manager.start_download, args=(download_id,)).start()
                    
                    return jsonify({
                        'status': 'success',
                        'download_id': download_id,
                        'url': url,
                        'save_path': save_path,
                        'parts': parts,
                        'youtube': is_youtube,
                        'format': youtube_format if is_youtube else None,
                        'formatType': youtube_format_type if is_youtube else None,
                        'requestedExt': youtube_requested_ext if is_youtube else None
                    })
                else:
                    return jsonify({'error': 'Failed to add download'}), 500
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/playlist', methods=['POST'])
        def download_playlist():
            """Download a playlist sequentially with concurrency limit"""
            data = request.get_json(force=True)
            url = data.get('url')
            default_folder = self.config_manager.get_download_folder()
            save_path = data.get('save_path', default_folder)
            parts = int(data.get('parts', 6))
            youtube_format = data.get('format', 'best')
            cookies_browser = data.get('cookies_browser') or data.get('cookiesBrowser')
            
            if not url:
                return jsonify({'error': 'URL is required'}), 400
            
            try:
                playlist_id = self.download_manager.download_playlist(
                    playlist_url=url,
                    save_dir=save_path,
                    parts=parts,
                    format_selector=youtube_format,
                    cookies_browser=cookies_browser
                )
                return jsonify({'status': 'success', 'playlist_id': playlist_id})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/downloads', methods=['GET'])
        def get_downloads():
            """Get all downloads"""
            try:
                downloads = self.download_manager.get_downloads()
                downloads_data = []
                for download in downloads:
                    downloads_data.append({
                        'id': download.id,
                        'filename': download.filename,
                        'url': download.url,
                        'save_path': download.save_path,
                        'status': download.status.value,
                        'progress': download.progress,
                        'speed': download.speed,
                        'file_size': download.file_size,
                        'downloaded': download.downloaded,
                        'estimated_time': download.estimated_time,
                        'created_at': download.created_at,
                        'completed_at': download.completed_at,
                        'error_message': download.error_message
                    })
                return jsonify({'downloads': downloads_data})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/config/download-folder', methods=['GET'])
        def get_download_folder():
            """Get the configured download folder"""
            try:
                folder = self.config_manager.get_download_folder()
                return jsonify({'download_folder': folder})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/config/download-folder', methods=['POST'])
        def set_download_folder():
            """Set the download folder"""
            try:
                data = request.get_json(force=True)
                folder = data.get('folder')
                if not folder:
                    return jsonify({'error': 'Folder is required'}), 400
                
                if self.config_manager.set_download_folder(folder):
                    return jsonify({'download_folder': self.config_manager.get_download_folder()})
                else:
                    return jsonify({'error': 'Failed to set download folder'}), 500
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/download/<download_id>/start', methods=['POST'])
        def start_download(download_id):
            """Start a specific download"""
            try:
                self.download_manager.start_download(download_id)
                return jsonify({'status': 'started', 'download_id': download_id})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/download/<download_id>/pause', methods=['POST'])
        def pause_download(download_id):
            """Pause a specific download"""
            try:
                self.download_manager.pause_download(download_id)
                return jsonify({'status': 'paused', 'download_id': download_id})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/download/<download_id>/resume', methods=['POST'])
        def resume_download(download_id):
            """Resume a specific download"""
            try:
                self.download_manager.resume_download(download_id)
                return jsonify({'status': 'resumed', 'download_id': download_id})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/download/<download_id>/cancel', methods=['POST'])
        def cancel_download(download_id):
            """Cancel a specific download"""
            try:
                self.download_manager.cancel_download(download_id)
                return jsonify({'status': 'cancelled', 'download_id': download_id})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/download/<download_id>', methods=['DELETE'])
        def remove_download(download_id):
            """Remove a download from history"""
            try:
                self.download_manager.remove_download(download_id)
                return jsonify({'status': 'removed', 'download_id': download_id})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/history', methods=['GET'])
        def get_history():
            """Get download history"""
            try:
                history = self.download_manager.get_download_history()
                history_data = []
                for download in history:
                    history_data.append({
                        'id': download.id,
                        'filename': download.filename,
                        'url': download.url,
                        'save_path': download.save_path,
                        'status': download.status.value,
                        'file_size': download.file_size,
                        'created_at': download.created_at,
                        'completed_at': download.completed_at,
                        'error_message': download.error_message
                    })
                return jsonify({'history': history_data})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/history', methods=['DELETE'])
        def clear_history():
            """Clear all download history"""
            try:
                self.download_manager.clear_history()
                return jsonify({'status': 'cleared'})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/video-info', methods=['POST'])
        def get_video_info():
            """Get available formats for a video URL (primarily YouTube)"""
            data = request.get_json(force=True)
            url = data.get('url')
            
            if not url:
                return jsonify({'error': 'URL is required'}), 400
            
            try:
                # Try to get video info using yt-dlp
                import subprocess
                import json
                
                # Use yt-dlp to extract video info
                cmd = [
                    'yt-dlp',
                    '--dump-json',
                    '--no-download',
                    '--no-warnings',
                    url
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    video_info = json.loads(result.stdout)
                    
                    # Extract available formats
                    formats = {}
                    
                    # Add video formats
                    available_formats = video_info.get('formats', [])
                    for fmt in available_formats:
                        if fmt.get('vcodec') != 'none' and fmt.get('height'):  # Video format
                            height = fmt.get('height')
                            ext = fmt.get('ext', 'mp4')
                            quality = f"{height}p"
                            
                            format_key = f"video-{quality}-{ext}"
                            if format_key not in formats:
                                formats[format_key] = {
                                    'ext': ext,
                                    'type': 'video',
                                    'quality': quality,
                                    'description': f'🎬 Video {quality} ({ext.upper()}) - {height}p Quality'
                                }
                    
                    # Add audio formats
                    for fmt in available_formats:
                        if fmt.get('acodec') != 'none' and fmt.get('vcodec') == 'none':  # Audio only
                            ext = fmt.get('ext', 'mp3')
                            abr = fmt.get('abr', 128)
                            
                            format_key = f"audio-{int(abr)}k-{ext}"
                            if format_key not in formats:
                                formats[format_key] = {
                                    'ext': ext,
                                    'type': 'audio',
                                    'quality': f'{int(abr)}kbps',
                                    'description': f'🎵 Audio ({ext.upper()}) - {int(abr)}kbps Quality'
                                }
                    
                    # Add subtitle option if available
                    if video_info.get('subtitles') or video_info.get('automatic_captions'):
                        formats['subtitle'] = {
                            'ext': 'srt',
                            'type': 'subtitle',
                            'quality': 'All Languages',
                            'description': '📝 Subtitles (SRT)'
                        }
                    
                    # Sort formats by quality (video first, then audio)
                    video_formats = {k: v for k, v in formats.items() if v['type'] == 'video'}
                    audio_formats = {k: v for k, v in formats.items() if v['type'] == 'audio'}
                    subtitle_formats = {k: v for k, v in formats.items() if v['type'] == 'subtitle'}
                    
                    # Sort video by quality (highest first)
                    video_sorted = dict(sorted(video_formats.items(), 
                                             key=lambda x: int(x[1]['quality'].replace('p', '')), 
                                             reverse=True))
                    
                    # Sort audio by bitrate (highest first)
                    audio_sorted = dict(sorted(audio_formats.items(),
                                             key=lambda x: int(x[1]['quality'].replace('kbps', '')),
                                             reverse=True))
                    
                    # Combine all formats
                    sorted_formats = {**video_sorted, **audio_sorted, **subtitle_formats}
                    
                    return jsonify({
                        'status': 'success',
                        'formats': sorted_formats,
                        'title': video_info.get('title', 'Unknown'),
                        'duration': video_info.get('duration'),
                        'uploader': video_info.get('uploader')
                    })
                else:
                    # Fallback to default formats if yt-dlp fails
                    return jsonify({
                        'status': 'fallback',
                        'formats': self._get_default_formats(),
                        'message': 'Using default formats - video info extraction failed'
                    })
                    
            except Exception as e:
                # Return default formats on any error
                return jsonify({
                    'status': 'fallback',
                    'formats': self._get_default_formats(),
                    'error': str(e)
                })
    
    def _get_default_formats(self):
        """Return default format options when dynamic detection fails"""
        return {
            'video-1080p-mp4': { 'ext': 'mp4', 'type': 'video', 'quality': '1080p', 'description': '🎬 Video Full HD (MP4) - Best Quality' },
            'video-720p-mp4': { 'ext': 'mp4', 'type': 'video', 'quality': '720p', 'description': '🎬 Video HD (MP4) - Good Quality' },
            'video-480p-mp4': { 'ext': 'mp4', 'type': 'video', 'quality': '480p', 'description': '🎬 Video (MP4) - Standard Quality' },
            'audio-320k-mp3': { 'ext': 'mp3', 'type': 'audio', 'quality': '320kbps', 'description': '🎵 Audio (MP3) - High Quality' },
            'audio-128k-mp3': { 'ext': 'mp3', 'type': 'audio', 'quality': '128kbps', 'description': '🎵 Audio (MP3) - Standard Quality' },
            'subtitle': { 'ext': 'srt', 'type': 'subtitle', 'quality': 'All Languages', 'description': '📝 Subtitles (SRT)' }
        }
    
    def run(self):
        self.app.run(port=8080, debug=False)
