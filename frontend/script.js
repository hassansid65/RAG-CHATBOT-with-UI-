// Configuration
const API_BASE_URL = 'http://localhost:8090';
const RAG_ENDPOINT = `${API_BASE_URL}/rag`;
const HEALTH_ENDPOINT = `${API_BASE_URL}/health`;

// DOM Elements
let questionInput, sendButton, chatMessages, charCount, topKSelect, statusDot, statusText, loadingOverlay, errorModal, errorMessage;

// State
let isConnected = false;
let isLoading = false;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    initializeDOMElements();
    setupEventListeners();
    checkConnection();
    autoResizeTextarea();
}

function initializeDOMElements() {
    questionInput = document.getElementById('questionInput');
    sendButton = document.getElementById('sendButton');
    chatMessages = document.getElementById('chatMessages');
    charCount = document.getElementById('charCount');
    topKSelect = document.getElementById('topK');
    statusDot = document.getElementById('statusDot');
    statusText = document.getElementById('statusText');
    loadingOverlay = document.getElementById('loadingOverlay');
    errorModal = document.getElementById('errorModal');
    errorMessage = document.getElementById('errorMessage');
    
    // Verify all elements are found
    if (!questionInput) {
        console.error('questionInput element not found');
        return;
    }
    
    // Ensure input field is focusable and editable
    questionInput.disabled = false;
    questionInput.readOnly = false;
    questionInput.focus();
}

// Event Listeners
function setupEventListeners() {
    if (!questionInput || !sendButton) {
        console.error('Required DOM elements not found');
        return;
    }
    
    // Send button click
    sendButton.addEventListener('click', sendMessage);
    
    // Enter key to send, Shift+Enter for new line
    questionInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Input validation
    questionInput.addEventListener('input', function() {
        updateCharCount();
        updateSendButton();
        autoResizeTextarea();
    });
    
    // Auto-resize textarea
    questionInput.addEventListener('input', autoResizeTextarea);
    
    // Focus input on click anywhere in the input container
    const inputContainer = document.querySelector('.input-container');
    if (inputContainer) {
        inputContainer.addEventListener('click', function() {
            questionInput.focus();
        });
    }
    
    // Close modal on escape
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeErrorModal();
        }
    });
    
    // Close modal on overlay click
    errorModal.addEventListener('click', function(e) {
        if (e.target === errorModal) {
            closeErrorModal();
        }
    });
}

// Connection Management
async function checkConnection() {
    try {
        const response = await fetch(HEALTH_ENDPOINT, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            },
        });
        
        if (response.ok) {
            setConnectionStatus(true);
        } else {
            setConnectionStatus(false);
        }
    } catch (error) {
        console.error('Connection check failed:', error);
        setConnectionStatus(false);
    }
}

function setConnectionStatus(connected) {
    isConnected = connected;
    
    if (connected) {
        statusDot.classList.add('connected');
        statusDot.classList.remove('error');
        statusText.textContent = 'Connected';
    } else {
        statusDot.classList.add('error');
        statusDot.classList.remove('connected');
        statusText.textContent = 'Disconnected';
    }
    
    updateSendButton();
}

// Message Handling
async function sendMessage() {
    const question = questionInput.value.trim();
    
    if (!question || !isConnected || isLoading) {
        return;
    }
    
    // Add user message to chat
    addMessage('user', question);
    
    // Clear input
    questionInput.value = '';
    updateCharCount();
    updateSendButton();
    autoResizeTextarea();
    
    // Show loading
    showLoading();
    
    try {
        const response = await fetch(RAG_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question: question,
                top_k: parseInt(topKSelect.value)
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Add assistant response to chat
        addMessage('assistant', data.answer, data.sources);
        
    } catch (error) {
        console.error('Error sending message:', error);
        showError('Failed to get response from the server. Please check your connection and try again.');
    } finally {
        hideLoading();
    }
}

function addMessage(type, content, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    
    const messageText = document.createElement('div');
    messageText.className = 'message-text';
    messageText.textContent = content;
    
    const messageTime = document.createElement('div');
    messageTime.className = 'message-time';
    messageTime.textContent = new Date().toLocaleTimeString();
    
    messageContent.appendChild(messageText);
    messageContent.appendChild(messageTime);
    
    // Add sources if available
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'sources';
        
        const sourcesTitle = document.createElement('div');
        sourcesTitle.className = 'sources-title';
        sourcesTitle.innerHTML = '<i class="fas fa-link"></i> Sources';
        
        sourcesDiv.appendChild(sourcesTitle);
        
        sources.forEach((source, index) => {
            const sourceItem = document.createElement('div');
            sourceItem.className = 'source-item';
            
            const sourceText = document.createElement('div');
            sourceText.className = 'source-text';
            sourceText.textContent = source.text || source.content || 'No content available';
            
            const sourceMeta = document.createElement('div');
            sourceMeta.className = 'source-meta';
            sourceMeta.textContent = `Source ${index + 1}${source.score ? ` (Score: ${source.score.toFixed(3)})` : ''}`;
            
            sourceItem.appendChild(sourceText);
            sourceItem.appendChild(sourceMeta);
            sourcesDiv.appendChild(sourceItem);
        });
        
        messageContent.appendChild(sourcesDiv);
    }
    
    messageDiv.appendChild(messageContent);
    
    // Remove welcome message if it exists
    const welcomeMessage = chatMessages.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }
    
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// UI Helpers
function updateCharCount() {
    if (!questionInput || !charCount) return;
    
    const count = questionInput.value.length;
    charCount.textContent = `${count}/1000`;
    
    if (count > 900) {
        charCount.style.color = '#ef4444';
    } else if (count > 700) {
        charCount.style.color = '#f59e0b';
    } else {
        charCount.style.color = 'var(--text-muted)';
    }
}

function updateSendButton() {
    if (!questionInput || !sendButton) return;
    
    const hasText = questionInput.value.trim().length > 0;
    sendButton.disabled = !hasText || !isConnected || isLoading;
}

function autoResizeTextarea() {
    if (!questionInput) return;
    
    questionInput.style.height = 'auto';
    questionInput.style.height = Math.min(questionInput.scrollHeight, 120) + 'px';
}

function showLoading() {
    isLoading = true;
    loadingOverlay.classList.add('show');
    updateSendButton();
}

function hideLoading() {
    isLoading = false;
    loadingOverlay.classList.remove('show');
    updateSendButton();
}

function showError(message) {
    errorMessage.textContent = message;
    errorModal.classList.add('show');
}

function closeErrorModal() {
    errorModal.classList.remove('show');
}

// Example question handler
function askQuestion(question) {
    questionInput.value = question;
    updateCharCount();
    updateSendButton();
    autoResizeTextarea();
    questionInput.focus();
}

// Utility Functions
function formatTimestamp(date) {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Periodic connection check
setInterval(checkConnection, 30000); // Check every 30 seconds

// Debug function to test input
function testInput() {
    console.log('Testing input field...');
    console.log('questionInput element:', questionInput);
    console.log('questionInput disabled:', questionInput?.disabled);
    console.log('questionInput readOnly:', questionInput?.readOnly);
    console.log('questionInput value:', questionInput?.value);
    
    if (questionInput) {
        questionInput.value = 'Test input';
        questionInput.focus();
        console.log('Input test completed');
    }
}

// Export functions for global access
window.askQuestion = askQuestion;
window.closeErrorModal = closeErrorModal;
window.testInput = testInput;
