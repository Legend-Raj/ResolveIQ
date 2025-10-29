import React, { useEffect, useState } from 'react'

type Message = {
  id?: number
  ticket_id?: number
  sender: string
  message: string
  created_at?: string
}

type Props = {
  ticketId: number
  onClose: () => void
}

export default function TicketModal({ ticketId, onClose }: Props) {
  const [ticket, setTicket] = useState<any>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [text, setText] = useState('')

  useEffect(() => { load(); }, [])

  async function load() {
    try {
      const token = localStorage.getItem('access_token')
      const headers: Record<string,string> = { 'Content-Type': 'application/json' }
      if (token) headers['Authorization'] = 'Bearer ' + token
      const r1 = await fetch(`http://127.0.0.1:8000/tickets/${ticketId}`, { headers })
      setTicket(await r1.json())
      const r2 = await fetch(`http://127.0.0.1:8000/tickets/${ticketId}/messages`, { headers })
      setMessages(await r2.json())
    } catch (e) { console.error(e) }
  }

  async function sendMessage() {
    if (!text) return
    try {
      const token = localStorage.getItem('access_token')
      const headers: Record<string,string> = { 'Content-Type': 'application/json' }
      if (token) headers['Authorization'] = 'Bearer ' + token
      await fetch(`http://127.0.0.1:8000/tickets/${ticketId}/messages`, { method: 'POST', headers, body: JSON.stringify({ message: text }) })
      setMessages(prev => [...prev, { sender: localStorage.getItem('username') || 'agent', message: text }])
      setText('')
    } catch (e) { console.error(e) }
  }

  async function resolveTicket() {
    try {
      const token = localStorage.getItem('access_token')
      const headers: Record<string,string> = { 'Content-Type': 'application/json' }
      if (token) headers['Authorization'] = 'Bearer ' + token
      await fetch(`http://127.0.0.1:8000/tickets/${ticketId}`, { method: 'PATCH', headers, body: JSON.stringify({ status: 'resolved' }) })
      onClose()
    } catch (e) { console.error(e) }
  }

  return (
    <div className="modal-backdrop show">
      <div className="modal ticket-modal">
        <div className="modal-head">
          <h3>Ticket {ticketId}</h3>
          <div><strong>Reporter:</strong> {ticket?.reporter}</div>
          <div><strong>Status:</strong> {ticket?.status}</div>
        </div>
        <div className="modal-body">
          <div className="messages">
            {messages.map((m, i) => (
              <div key={i} className={`msg ${m.sender && m.sender.startsWith('agent') ? 'agent' : 'user'}`}>
                <strong>{m.sender}:</strong> {m.message}
              </div>
            ))}
          </div>
        </div>
        <div className="modal-actions">
          <input value={text} onChange={e => setText(e.target.value)} placeholder="Type reply..." />
          <button className="btn" onClick={sendMessage}>Send</button>
          <button className="btn secondary" onClick={resolveTicket}>Resolve</button>
          <button className="btn" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  )
}
