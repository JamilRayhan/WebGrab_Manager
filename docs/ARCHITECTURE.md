# Architecture Overview

## SOLID Principles
- **Single Responsibility**: Each module/class has one responsibility
- **Open/Closed**: Easily extendable for new features
- **Liskov Substitution**: Interface-based design
- **Interface Segregation**: Small, focused interfaces
- **Dependency Inversion**: Services depend on abstractions

## Main Components
- `src/download_manager.py`: Core download logic
- `src/idm_server.py`: REST API server
- `src/idm_ui.py`: PyQt5 GUI
- `browser_extension/`: Chrome extension for interception

## Extension Integration
- Intercepts downloads via browser APIs
- Communicates with IDM server over HTTP
- Supports YouTube and direct file downloads
