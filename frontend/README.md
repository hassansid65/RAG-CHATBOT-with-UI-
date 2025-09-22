# RAG Chat Frontend

A beautiful, modern web interface for interacting with your RAG (Retrieval-Augmented Generation) system.

## Features

- 🎨 **Modern Design**: Clean, responsive interface with smooth animations
- 💬 **Real-time Chat**: Interactive chat interface with message history
- 🔍 **Source Display**: Shows relevant document sources for each answer
- ⚡ **Live Status**: Connection status indicator
- 📱 **Responsive**: Works on desktop, tablet, and mobile devices
- 🎯 **Smart Input**: Auto-resizing textarea with character count
- 🔧 **Configurable**: Adjustable top-k parameter for search results

## Getting Started

1. Make sure your backend server is running on `localhost:8090`
2. Open `index.html` in your web browser
3. Start asking questions about your uploaded documents!

## API Integration

The frontend connects to the following endpoints:

- `POST /rag` - Main RAG chat endpoint
- `GET /health` - Health check for connection status

## Configuration

The API base URL is configured in `script.js`:

```javascript
const API_BASE_URL = 'http://localhost:8090';
```

## Browser Compatibility

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## File Structure

```
frontend/
├── index.html      # Main HTML file
├── styles.css      # CSS styles and animations
├── script.js       # JavaScript functionality
└── README.md       # This file
```

## Customization

### Styling
Modify `styles.css` to customize colors, fonts, and layout. The CSS uses CSS custom properties (variables) for easy theming.

### API Endpoints
Update the API configuration in `script.js` if your backend runs on a different port or host.

### Features
Add new features by extending the JavaScript functionality in `script.js`.
