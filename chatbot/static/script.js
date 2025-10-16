document.addEventListener('DOMContentLoaded', function() {
    const chatBox = document.getElementById('chatBox');
    const userInput = document.getElementById('userInput');
    const sendButton = document.getElementById('sendButton');
    const voiceButton = document.getElementById('voiceButton');
    const feedbackArea = document.getElementById('feedbackArea');
    const feedbackComment = document.getElementById('feedbackComment');
    const submitFeedback = document.getElementById('submitFeedback');
    
    let conversationId = generateConversationId();
    let currentBotMessageId = null;
    let recognition = null;
    
    // Initialize voice recognition if available
    if ('webkitSpeechRecognition' in window) {
        recognition = new webkitSpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        
        recognition.onresult = function(event) {
            const transcript = event.results[0][0].transcript;
            userInput.value = transcript;
            sendMessage();
        };
        
        recognition.onerror = function(event) {
            console.error('Speech recognition error', event.error);
            addMessage('bot', "Sorry, I couldn't understand your voice. Please try typing.");
        };
    } else {
        voiceButton.style.display = 'none';
    }
    
    // Event listeners
    sendButton.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    voiceButton.addEventListener('click', toggleVoiceRecognition);
    
    document.querySelectorAll('.star').forEach(star => {
        star.addEventListener('click', function() {
            document.querySelectorAll('.star').forEach(s => s.classList.remove('active'));
            this.classList.add('active');
        });
    });
    
    submitFeedback.addEventListener('click', submitUserFeedback);
    
    // Initial bot greeting
    setTimeout(() => {
        addMessage('bot', "Hello! I'm your AI assistant. How can I help you today?");
    }, 500);
    
    function sendMessage() {
        const message = userInput.value.trim();
        if (message === '') return;
        
        addMessage('user', message);
        userInput.value = '';
        
        // Show typing indicator
        const typingIndicator = document.createElement('div');
        typingIndicator.className = 'message bot-message typing-indicator';
        typingIndicator.innerHTML = '<span></span><span></span><span></span>';
        chatBox.appendChild(typingIndicator);
        chatBox.scrollTop = chatBox.scrollHeight;
        
        // Send to server
        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Conversation-ID': conversationId
            },
            body: JSON.stringify({ text: message })
        })
        .then(response => response.json())
        .then(data => {
            // Remove typing indicator
            chatBox.removeChild(typingIndicator);
            
            // Add bot response
            currentBotMessageId = 'msg-' + Date.now();
            addMessage('bot', data.response, currentBotMessageId);
            
            // Show feedback area
            feedbackArea.style.display = 'block';
            chatBox.scrollTop = chatBox.scrollHeight;
        })
        .catch(error => {
            console.error('Error:', error);
            chatBox.removeChild(typingIndicator);
            addMessage('bot', "Sorry, I encountered an error. Please try again.");
        });
    }
    
    function toggleVoiceRecognition() {
        if (recognition) {
            if (voiceButton.classList.contains('listening')) {
                recognition.stop();
                voiceButton.classList.remove('listening');
                voiceButton.textContent = '🎤';
            } else {
                recognition.start();
                voiceButton.classList.add('listening');
                voiceButton.textContent = '🔴';
            }
        }
    }
    
    function submitUserFeedback() {
        const ratingElement = document.querySelector('.star.active');
        if (!ratingElement) {
            alert('Please select a rating');
            return;
        }
        
        const rating = ratingElement.dataset.rating;
        const comment = feedbackComment.value.trim();
        
        fetch('/feedback', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                conversation_id: conversationId,
                rating: rating,
                comment: comment
            })
        })
        .then(response => response.json())
        .then(data => {
            feedbackArea.style.display = 'none';
            feedbackComment.value = '';
            document.querySelectorAll('.star').forEach(s => s.classList.remove('active'));
        })
        .catch(error => {
            console.error('Error submitting feedback:', error);
        });
    }
    
    function addMessage(sender, text, id = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        if (id) messageDiv.id = id;
        
        const messageContent = document.createElement('div');
        messageContent.textContent = text;
        messageDiv.appendChild(messageContent);
        
        const timestamp = document.createElement('div');
        timestamp.className = 'timestamp';
        timestamp.textContent = new Date().toLocaleTimeString();
        messageDiv.appendChild(timestamp);
        
        chatBox.appendChild(messageDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
    }
    
    function generateConversationId() {
        return 'conv-' + Math.random().toString(36).substr(2, 9);
    }
});
