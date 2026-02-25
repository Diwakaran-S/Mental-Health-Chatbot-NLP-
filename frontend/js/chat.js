class MindCareChat {
    constructor() {
        this.sessionId = null;
        this.socket = null;
        this.isConnected = false;
        this.messageHistory = [];

        // DOM Elements
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.charCount = document.getElementById('charCount');
        this.welcomeContainer = document.getElementById('welcomeContainer');
        this.sentimentBadge = document.getElementById('sentimentBadge');
        this.sentimentText = document.getElementById('sentimentText');
        this.moodDisplay = document.getElementById('moodDisplay');
        this.moodFill = document.getElementById('moodFill');
        this.sidebar = document.getElementById('sidebar');
        this.menuToggle = document.getElementById('menuToggle');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.toastContainer = document.getElementById('toastContainer');

        this.init();
    }

    init() {
        this.initSocket();
        this.bindEvents();
        this.autoResizeTextarea();
    }

    // ==================== Socket.IO Connection ====================
    initSocket() {
        try {
            this.socket = io(window.location.origin, {
                transports: ['websocket', 'polling'],
                reconnection: true,
                reconnectionAttempts: 5,
                reconnectionDelay: 1000
            });

            this.socket.on('connect', () => {
                console.log('Connected to server');
                this.isConnected = true;
                this.showToast('Connected to MindCare', 'success');
            });

            this.socket.on('connected', (data) => {
                this.sessionId = data.session_id;
                console.log('Session ID:', this.sessionId);
            });

            this.socket.on('bot_response', (data) => {
                this.hideTyping();
                this.addBotMessage(data);
            });

            this.socket.on('session_reset', (data) => {
                this.sessionId = data.session_id;
                this.resetChatUI();
                this.showToast('New conversation started', 'info');
            });

            this.socket.on('disconnect', () => {
                this.isConnected = false;
                console.log('Disconnected from server');
            });

            this.socket.on('connect_error', (error) => {
                console.error('Connection error:', error);
                this.isConnected = false;
                this.showToast('Connection error. Using REST API fallback.', 'warning');
            });

        } catch (error) {
            console.error('Socket initialization error:', error);
            this.isConnected = false;
        }
    }

    // ==================== Event Bindings ====================
    bindEvents() {
        // Send button
        this.sendBtn.addEventListener('click', () => this.sendMessage());

        // Enter key
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Input changes
        this.messageInput.addEventListener('input', () => {
            this.updateCharCount();
            this.updateSendButton();
            this.autoResizeTextarea();
        });

        // Quick action buttons
        document.querySelectorAll('.quick-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const message = btn.getAttribute('data-message');
                this.messageInput.value = message;
                this.sendMessage();
                this.closeSidebar();
            });
        });

        // Welcome cards
        document.querySelectorAll('.welcome-card').forEach(card => {
            card.addEventListener('click', () => {
                const message = card.getAttribute('data-message');
                this.messageInput.value = message;
                this.sendMessage();
            });
        });

        // New chat button
        this.newChatBtn.addEventListener('click', () => {
            this.resetSession();
            this.closeSidebar();
        });

        // Mobile menu toggle
        this.menuToggle.addEventListener('click', () => {
            this.toggleSidebar();
        });

        // Close sidebar on overlay click
        document.addEventListener('click', (e) => {
            if (this.sidebar.classList.contains('open') &&
                !this.sidebar.contains(e.target) &&
                e.target !== this.menuToggle) {
                this.closeSidebar();
            }
        });
    }

    // ==================== Message Sending ====================
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // Hide welcome screen
        if (this.welcomeContainer) {
            this.welcomeContainer.style.display = 'none';
        }

        // Add user message to chat
        this.addUserMessage(message);

        // Clear input
        this.messageInput.value = '';
        this.updateCharCount();
        this.updateSendButton();
        this.autoResizeTextarea();

        // Show typing indicator
        this.showTyping();

        // Send via WebSocket or REST API
        if (this.isConnected && this.socket) {
            this.socket.emit('send_message', {
                message: message,
                session_id: this.sessionId
            });
        } else {
            await this.sendViaREST(message);
        }
    }

    async sendViaREST(message) {
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: message,
                    session_id: this.sessionId || 'default'
                })
            });

            const data = await response.json();
            this.hideTyping();

            if (data.session_id) {
                this.sessionId = data.session_id;
            }

            this.addBotMessage(data);
        } catch (error) {
            this.hideTyping();
            this.addBotMessage({
                response: "I am sorry, I am having trouble connecting right now. Please try again in a moment. Your patience is appreciated.",
                intent: 'error',
                confidence: 0
            });
            this.showToast('Connection error', 'error');
        }
    }

    // ==================== Message Display ====================
    addUserMessage(message) {
        const wrapper = document.createElement('div');
        wrapper.className = 'message-wrapper user';

        const time = this.getCurrentTime();

        wrapper.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-user"></i>
            </div>
            <div class="message-content">
                <div class="message-bubble">${this.escapeHtml(message)}</div>
                <div class="message-time">${time}</div>
            </div>
        `;

        this.chatMessages.appendChild(wrapper);
        this.scrollToBottom();
    }

    addBotMessage(data) {
        const wrapper = document.createElement('div');
        const isCrisis = data.is_crisis || data.intent === 'crisis';
        wrapper.className = `message-wrapper bot${isCrisis ? ' crisis' : ''}`;

        const time = this.getCurrentTime();
        const formattedResponse = this.formatMessage(data.response);

        // Build confidence tag
        let confidenceClass = 'low';
        if (data.confidence > 0.7) confidenceClass = 'high';
        else if (data.confidence > 0.4) confidenceClass = 'medium';

        // Meta info
        let metaHTML = '';
        if (data.intent && data.intent !== 'error') {
            const displayIntent = data.intent.replace(/_/g, ' ');
            metaHTML = `
                <div class="message-meta">
                    <span class="intent-tag">${displayIntent}</span>
                    <span class="confidence-tag ${confidenceClass}">
                        ${Math.round(data.confidence * 100)}% match
                    </span>
                </div>
            `;
        }

        wrapper.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-brain"></i>
            </div>
            <div class="message-content">
                <div class="message-bubble">${formattedResponse}</div>
                <div class="message-time">${time}</div>
                ${metaHTML}
            </div>
        `;

        this.chatMessages.appendChild(wrapper);
        this.scrollToBottom();

        // Update UI elements
        this.updateSentimentBadge(data);
        this.updateMoodTracker(data);
    }

    // ==================== Message Formatting ====================
    formatMessage(text) {
        if (!text) return '';

        // Escape HTML first
        let formatted = this.escapeHtml(text);

        // Bold: **text**
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Italic: _text_
        formatted = formatted.replace(/_(.*?)_/g, '<em>$1</em>');

        // Convert newlines to <br>
        formatted = formatted.replace(/\n/g, '<br>');

        // Convert bullet points
        formatted = formatted.replace(/• /g, '&nbsp;&nbsp;• ');

        // Convert URLs to links
        formatted = formatted.replace(
            /(https?:\/\/[^\s<]+)/g,
            '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>'
        );

        return formatted;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // ==================== UI Updates ====================
    updateSentimentBadge(data) {
        const badge = this.sentimentBadge;
        const text = this.sentimentText;

        badge.classList.remove('positive', 'negative', 'crisis');

        if (data.is_crisis) {
            badge.classList.add('crisis');
            text.textContent = 'Crisis Detected';
            return;
        }

        if (data.sentiment) {
            const sentiment = typeof data.sentiment === 'object'
                ? data.sentiment.sentiment
                : data.sentiment;

            if (['positive', 'slightly_positive'].includes(sentiment)) {
                badge.classList.add('positive');
                text.textContent = 'Positive';
            } else if (['negative', 'slightly_negative'].includes(sentiment)) {
                badge.classList.add('negative');
                text.textContent = 'Struggling';
            } else {
                text.textContent = 'Neutral';
            }
        }
    }

    updateMoodTracker(data) {
        const moodDisplay = this.moodDisplay;
        const moodFill = this.moodFill;

        if (!data.sentiment || typeof data.sentiment !== 'object') return;

        const polarity = data.sentiment.polarity || 0;
        const percentage = ((polarity + 1) / 2) * 100;

        moodFill.style.width = `${percentage}%`;

        let moodIcon, moodText;
        if (polarity > 0.3) {
            moodIcon = '<i class="fas fa-smile"></i>'; moodText = 'Feeling positive';
        } else if (polarity > 0.05) {
            moodIcon = '<i class="fas fa-smile"></i>'; moodText = 'Doing okay';
        } else if (polarity > -0.05) {
            moodIcon = '<i class="fas fa-meh"></i>'; moodText = 'Neutral';
        } else if (polarity > -0.3) {
            moodIcon = '<i class="fas fa-frown"></i>'; moodText = 'Feeling down';
        } else {
            moodIcon = '<i class="fas fa-sad-tear"></i>'; moodText = 'Struggling';
        }

        if (data.is_crisis) {
            moodIcon = '<i class="fas fa-exclamation-circle"></i>'; moodText = 'Needs support';
        }

        moodDisplay.innerHTML = `
            <div class="mood-emoji">${moodIcon}</div>
            <div class="mood-text">${moodText}</div>
        `;
    }

    // ==================== Typing Indicator ====================
    showTyping() {
        this.typingIndicator.classList.add('active');
        this.scrollToBottom();
    }

    hideTyping() {
        this.typingIndicator.classList.remove('active');
    }

    // ==================== Utility Functions ====================
    scrollToBottom() {
        setTimeout(() => {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }, 50);
    }

    getCurrentTime() {
        return new Date().toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    updateCharCount() {
        const length = this.messageInput.value.length;
        this.charCount.textContent = `${length}/1000`;

        if (length > 900) {
            this.charCount.style.color = '#ef4444';
        } else {
            this.charCount.style.color = '';
        }
    }

    updateSendButton() {
        this.sendBtn.disabled = !this.messageInput.value.trim();
    }

    autoResizeTextarea() {
        const textarea = this.messageInput;
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }

    // ==================== Session Management ====================
    resetSession() {
        if (this.socket && this.isConnected) {
            this.socket.emit('reset_session', {
                session_id: this.sessionId
            });
        }
        this.resetChatUI();
    }

    resetChatUI() {
        // Clear messages
        this.chatMessages.innerHTML = '';

        // Show welcome screen
        const welcome = document.createElement('div');
        welcome.className = 'welcome-container';
        welcome.id = 'welcomeContainer';
        welcome.innerHTML = `
            <div class="welcome-icon">
                <i class="fas fa-heart"></i>
            </div>
            <h2>Welcome to MindCare</h2>
            <p>A safe, confidential space to express your feelings.<br>
            I'm here to listen, support, and guide you.</p>
            <div class="welcome-cards">
                <div class="welcome-card" data-message="I need someone to talk to">
                    <i class="fas fa-comments"></i>
                    <span>Talk about feelings</span>
                </div>
                <div class="welcome-card" data-message="Help me with coping strategies">
                    <i class="fas fa-hand-holding-heart"></i>
                    <span>Coping strategies</span>
                </div>
                <div class="welcome-card" data-message="Guide me through a breathing exercise">
                    <i class="fas fa-lungs"></i>
                    <span>Breathing exercise</span>
                </div>
                <div class="welcome-card" data-message="I want to learn about mindfulness">
                    <i class="fas fa-spa"></i>
                    <span>Mindfulness</span>
                </div>
            </div>
        `;

        this.chatMessages.appendChild(welcome);
        this.welcomeContainer = welcome;

        // Re-bind welcome card events
        welcome.querySelectorAll('.welcome-card').forEach(card => {
            card.addEventListener('click', () => {
                const message = card.getAttribute('data-message');
                this.messageInput.value = message;
                this.sendMessage();
            });
        });

        // Reset mood tracker
        this.moodFill.style.width = '50%';
        this.moodDisplay.innerHTML = `
            <div class="mood-emoji"><i class="fas fa-comment-dots"></i></div>
            <div class="mood-text">Share how you're feeling</div>
        `;

        // Reset sentiment
        this.sentimentBadge.classList.remove('positive', 'negative', 'crisis');
        this.sentimentText.textContent = 'Neutral';
    }

    // ==================== Sidebar ====================
    toggleSidebar() {
        this.sidebar.classList.toggle('open');
    }

    closeSidebar() {
        this.sidebar.classList.remove('open');
    }

    // ==================== Toast Notifications ====================
    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;

        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            warning: 'fas fa-exclamation-triangle',
            info: 'fas fa-info-circle'
        };

        toast.innerHTML = `
            <i class="${icons[type] || icons.info}"></i>
            <span>${message}</span>
        `;

        this.toastContainer.appendChild(toast);

        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 4000);
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.mindCareChat = new MindCareChat();
});