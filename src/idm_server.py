from flask import Flask, request, jsonify
import os
import threading

class IDMServer:
    def __init__(self, download_manager):
        self.app = Flask(__name__)
        self.download_manager = download_manager
        self.setup_routes()
    
    def setup_routes(self):
        @self.app.route('/download', methods=['POST'])
        def add_download():
            """Add a new download to the queue"""
            data = request.get_json(force=True)
            url = data.get('url')
            save_path = data.get('save_path', os.path.expanduser('~/Downloads/' + os.path.basename(url.split('?')[0])))
            parts = int(data.get('parts', 6))
            
            if not url:
                return jsonify({'error': 'URL is required'}), 400
            
            try:
                download_id = self.download_manager.add_download(url, save_path, parts)
                if download_id:
                    # Auto-start the download
                    threading.Thread(target=self.download_manager.start_download, args=(download_id,)).start()
                    return jsonify({
                        'status': 'success',
                        'download_id': download_id,
                        'url': url,
                        'save_path': save_path,
                        'parts': parts
                    })
                else:
                    return jsonify({'error': 'Failed to add download'}), 500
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
    
    def run(self):
        self.app.run(port=8080, debug=False)
