import React, { useState } from 'react';
import './App.css';
import udbLogo from './assets/logo-udb.png'; // Assure-toi que le logo est bien là

function App() {
  const [messages, setMessages] = useState([
    { text: "Bienvenue sur l'Assistant IA de l'UDB. Comment puis-je vous aider ?", isAi: true }
  ]);
  const [input, setInput] = useState("");

  const sendMessage = async () => {
    if (!input.trim()) return;
    const newMessages = [...messages, { text: input, isAi: false }];
    setMessages(newMessages);
    setInput("");

    try {
      const response = await fetch("http://localhost:5678/webhook-test/assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chatInput: input }),
      });
      const data = await response.json();
      setMessages([...newMessages, { text: data.output, isAi: true }]);
    } catch (error) {
      setMessages([...newMessages, { text: "Erreur de connexion avec n8n.", isAi: true }]);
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
            <p className="status"><span className="dot"></span> développé par Alida Ndin</p>
          </div>
        </div>

        <div className="sidebar-chat-box">
          {messages.map((msg, index) => (
            <div key={index} className={`msg-row ${msg.isAi ? 'ai' : 'user'}`}>
              <div className="msg-bubble">{msg.text}</div>
            </div>
          ))}
        </div>

        <div className="sidebar-input-area">
          <input 
            value={input} 
            onChange={(e) => setInput(e.target.value)}
            placeholder="Posez votre question..."
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
          />
          <button onClick={sendMessage}>➤</button>
        </div>
      </div>
    </div>
  );
}

export default App;