import { useState, useRef, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { sendMessage } from '../store/chatSlice'

export default function ChatAssistant() {
  const dispatch = useDispatch()
  const { messages, status } = useSelector((s) => s.chat)
  const [input, setInput] = useState('')
  const scrollRef = useRef(null)

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  const handleSend = () => {
    const text = input.trim()
    if (!text || status === 'loading') return
    dispatch(sendMessage(text))
    setInput('')
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSend()
  }

  return (
    <div className="panel chat-panel">
      <div className="chat-header">AI Assistant</div>
      <div className="chat-subheader">
        Ask about past interactions, get summaries, or request follow-up suggestions
      </div>

      <div className="chat-messages" ref={scrollRef}>
        {messages.length === 0 && (
          <div className="empty-state">
            Try: "What did we discuss with Dr. Smith last time?"
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble ${m.role}`}>
            {m.text}
            {m.toolUsed && <div className="chat-tool-tag">tool: {m.toolUsed}</div>}
          </div>
        ))}
        {status === 'loading' && (
          <div className="chat-bubble assistant">Thinking...</div>
        )}
      </div>

      <div className="chat-input-row">
        <input
          type="text"
          placeholder="Ask the assistant..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button className="btn btn-primary" onClick={handleSend} disabled={status === 'loading'}>
          Send
        </button>
      </div>
    </div>
  )
}
