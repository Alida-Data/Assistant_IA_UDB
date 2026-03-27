const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');

// URL de ton Webhook n8n (Production car ton workflow est "Published")
const N8N_WEBHOOK_URL = 'http://localhost:5678/webhook/assistant';

function appendMessage(text, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', sender);
    messageDiv.innerText = text;
    chatMessages.appendChild(messageDiv);
    
    // Scroll automatique vers le bas
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    // 1. Afficher le message de l'utilisateur
    appendMessage(message, 'user');
    userInput.value = '';

    // 2. Afficher un indicateur de chargement
    const loadingDiv = document.createElement('div');
    loadingDiv.classList.add('message', 'assistant');
    loadingDiv.innerText = "...";
    chatMessages.appendChild(loadingDiv);

    try {
        // 3. Appel à n8n
        const response = await fetch(N8N_WEBHOOK_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ chatInput: message })
        });

        const data = await response.json();
        
        // 4. Retirer l'indicateur de chargement et afficher la réponse
        chatMessages.removeChild(loadingDiv);
        
        // On suppose que n8n renvoie la réponse dans un champ nommé 'output'
        const botResponse = data.output || "Désolé, je n'ai pas pu traiter votre demande.";
        appendMessage(botResponse, 'assistant');

    } catch (error) {
        chatMessages.removeChild(loadingDiv);
        appendMessage("Erreur de connexion avec le serveur UDB.", 'assistant');
        console.error("Erreur détaillée:", error);
    }
}

// Écouteur pour le bouton
sendBtn.addEventListener('click', sendMessage);

// Écouteur pour la touche "Entrée"
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});