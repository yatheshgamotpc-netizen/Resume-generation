function appendMessage(message, sender) {
    const chatHistory = document.getElementById('chat-history');
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('chat-message');
    if (sender === 'bot') {
        messageDiv.classList.add('bot-message');
    } else {
        messageDiv.classList.add('user-message');
    }
    messageDiv.textContent = message;
    chatHistory.appendChild(messageDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

function sendMessage() {
    const inputField = document.getElementById('user-input');
    const message = inputField.value.trim();

    if (message === '') return;

    // Add user message
    appendMessage(message, 'user');
    inputField.value = '';

    // Show typing indicator
    const typingDiv = document.createElement('div');
    typingDiv.classList.add('chat-message', 'bot-message');
    typingDiv.id = 'typing-indicator';
    typingDiv.textContent = "Typing...";
    document.getElementById('chat-history').appendChild(typingDiv);

    // Simulate thinking
    // In a real implementation this would fetch from /api/chat
    fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: message }),
    })
        .then(response => response.json())
        .then(data => {
            // Remove typing indicator
            const indicator = document.getElementById('typing-indicator');
            if (indicator) indicator.remove();

            appendMessage(data.response, 'bot');

            if (data.status === 'finished') {
                const linkDiv = document.createElement('div');
                linkDiv.classList.add('chat-message', 'bot-message');
                linkDiv.innerHTML = '<strong>Resume Generated!</strong> <br> <a href="/dashboard" style="color: blue;">Go to Dashboard to Download</a>';
                document.getElementById('chat-history').appendChild(linkDiv);
            }
        })
        .catch((error) => {
            console.error('Error:', error);
            appendMessage("Sorry, I encountered an error.", 'bot');
        });
}

// Allow Enter key to send
document.getElementById('user-input').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});
