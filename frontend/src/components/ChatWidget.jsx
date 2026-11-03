import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import ReactMarkdown from 'react-markdown'
import { apiJson } from '../api'

const ChatIcon = () => (
    <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
        <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 14H5.2L4 17.2V4h16v12z" />
        <path d="M7 9h10v2H7zM7 6h10v2H7z" />
    </svg>
)

const ChatWidget = () => {
    const { user } = useAuth()
    const [isOpen, setIsOpen] = useState(false)
    const [messages, setMessages] = useState([
        { role: 'ai', content: '¡Hola! Pregúntame sobre la disponibilidad de las propiedades. Por ejemplo: "¿Cuándo me toca a mí?" o "¿Quién tiene Cartagena la próxima semana?"' }
    ])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)

    const sendMessage = async () => {
        if (!input.trim() || loading) return

        const userMessage = input.trim()
        setInput('')

        // Build history from previous messages (skip initial greeting)
        // Only include actual conversation turns, not the welcome message
        const history = messages
            .slice(1)  // Skip the initial AI greeting
            .map(msg => ({
                role: msg.role === 'ai' ? 'model' : 'user',
                content: msg.content
            }))

        setMessages((prev) => [...prev, { role: 'user', content: userMessage }])
        setLoading(true)

        try {
            const data = await apiJson(user, '/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: userMessage,
                    history: history  // Send previous conversation
                }),
            })

            setMessages((prev) => [...prev, { role: 'ai', content: data.response }])
        } catch (err) {
            console.error('Error sending chat message:', err)
            setMessages((prev) => [
                ...prev,
                { role: 'ai', content: 'No pude enviar tu mensaje. Intenta cerrar sesión e ingresar de nuevo.' }
            ])
        } finally {
            setLoading(false)
        }
    }

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            sendMessage()
        }
    }

    return (
        <div className="chat-widget">
            {isOpen && (
                <div className="glass chat-panel">
                    <div className="chat-header">
                        <h3>🤖 Asistente AI</h3>
                        <button className="chat-close" onClick={() => setIsOpen(false)}>×</button>
                    </div>

                    <div className="chat-messages">
                        {messages.map((msg, i) => (
                            <div key={i} className={`chat-message ${msg.role}`}>
                                {msg.role === 'ai' ? (
                                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                                ) : (
                                    msg.content
                                )}
                            </div>
                        ))}
                        {loading && (
                            <div className="chat-message ai loading">
                                <span className="loading-dots">
                                    <span></span><span></span><span></span>
                                </span>
                            </div>
                        )}
                    </div>

                    <div className="chat-input-wrapper">
                        <input
                            type="text"
                            className="chat-input"
                            placeholder="Escribe tu pregunta..."
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={handleKeyDown}
                            disabled={loading}
                        />
                        <button
                            className="chat-send"
                            onClick={sendMessage}
                            disabled={loading || !input.trim()}
                        >
                            Enviar
                        </button>
                    </div>
                </div>
            )}

            <button className="chat-toggle" onClick={() => setIsOpen(!isOpen)}>
                <ChatIcon />
            </button>
        </div>
    )
}

export default ChatWidget
