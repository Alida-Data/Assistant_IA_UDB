import React, { useState } from 'react';
import './App.css';
import udbLogo from './assets/logo-udb.png';

function App() {
  const [messages, setMessages] = useState([
    { text: "Bienvenue sur l'Assistant IA de l'UDB. Comment puis-je vous aider ?", isAi: true }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;
    
    // 1. Ajouter le message de l'utilisateur et préparer une bulle vide pour l'IA
    const userMessage = { text: input, isAi: false };
    const currentMessages = [...messages, userMessage];
    setMessages([...currentMessages, { text: "", isAi: true }]);
    
    const currentInput = input; 
    setInput("");
    setIsLoading(true);

    try {
      // 2. Appel au backend avec Stream
      const response = await fetch("http://13.39.8.176:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: currentInput }),
      });

      if (!response.ok) throw new Error("Le serveur a renvoyé une erreur.");

      // --- LOGIQUE DE LECTURE DU FLUX (STREAM) ---
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let accumulatedText = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        // Décodage du morceau de texte reçu
        const chunk = decoder.decode(value, { stream: true });
        accumulatedText += chunk;

        // 3. Mise à jour en temps réel de la dernière bulle IA
        setMessages((prev) => {
          const updated = [...prev];
          updated[updated.length - 1].text = accumulatedText;
          return updated;
        });
      }

    } catch (error) {
      console.error("Erreur Backend:", error);
      setMessages((prev) => [
        ...prev.slice(0, -1), // Supprime la bulle vide si erreur
        { text: "Désolé, je rencontre des difficultés pour me connecter. Vérifie ton serveur AWS.", isAi: true }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="main-layout">
      {/* Partie gauche : Site UDB */}
      <div className="website-container">
        <iframe 
          src="https://udb-sn.com/index.php?u=Presentation" 
          title="Site UDB"
          className="udb-iframe"
        ></iframe>
      </div>

      {/* Partie droite : Assistant IA */}
      <div className="sidebar-assistant">
        <div className="sidebar-header">
          <img src={udbLogo} alt="Logo UDB" className="sidebar-logo" />
          <div>
            <h3>Assistant IA UDB</h3>
            <p className="status">
              <span className="dot" style={{ backgroundColor: isLoading ? '#ffcc00' : '#2ecc71' }}></span> 
              développé par Alida Ndin
            </p>
          </div>
        </div>

        <div className="sidebar-chat-box">
          {messages.map((msg, index) => (
            <div key={index} className={`msg-row ${msg.isAi ? 'ai' : 'user'}`}>
              <div className="msg-bubble">
                <span style={{ whiteSpace: 'pre-wrap' }}>{msg.text}</span>
              </div>
            </div>
          ))}
          {/* On n'affiche le texte "réfléchit" que si le texte de l'IA est encore vide */}
          {isLoading && messages[messages.length - 1].text === "" && (
            <div className="msg-row ai">
              <div className="msg-bubble loading">L'assistant prépare la réponse...</div>
            </div>
          )}
        </div>

        <div className="sidebar-input-area">
          <input 
            value={input} 
            onChange={(e) => setInput(e.target.value)}
            placeholder="Posez votre question..."
            onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
            disabled={isLoading}
          />
          <button onClick={sendMessage} disabled={isLoading}>
            {isLoading ? "..." : "➤"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;