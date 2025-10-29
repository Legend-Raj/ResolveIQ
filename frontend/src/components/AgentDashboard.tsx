import React, { useEffect, useState } from 'react'

type Ticket = {
  id: number
  reporter?: string
  message?: string
  status?: string
  assignee?: string | null
  created_at?: string
  updated_at?: string
}

import TicketModal from './TicketModal'

export default function AgentDashboard() {
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [loading, setLoading] = useState(false)
  const [selected, setSelected] = useState<number | null>(null)
  const [username, setUsername] = useState<string>('')
  const [activeFilter, setActiveFilter] = useState<string>('all')

  useEffect(() => { 
    const user = localStorage.getItem('username') || 'Agent';
    setUsername(user);
    loadTickets();
  }, [])

  async function loadTickets(filter?: string) {
    setLoading(true)
    try {
      const token = localStorage.getItem('access_token')
      if (!token) {
        window.location.href = '/login.html';
        return;
      }
      
      // Build query params based on filter
      let url = 'http://127.0.0.1:8000/tickets';
      const params = new URLSearchParams();
      
      const filterType = filter || activeFilter;
      
      switch (filterType) {
        case 'unassigned':
          params.set('assignee', 'unassigned');
          break;
        case 'my-tickets':
          params.set('my_tickets', 'true');
          break;
        case 'open':
          params.set('status', 'open');
          break;
        case 'pending':
          params.set('status', 'pending');
          break;
        case 'solved':
          params.set('status', 'solved');
          break;
        case 'closed':
          params.set('status', 'closed');
          break;
        case 'spam':
          params.set('is_spam', 'true');
          break;
        case 'all':
        default:
          // No filters for "all tickets"
          break;
      }
      
      if (params.toString()) {
        url += '?' + params.toString();
      }
      
      const headers: Record<string,string> = { 'Authorization': 'Bearer ' + token }
      const res = await fetch(url, { headers })
      if (res.status === 401) {
        // Token expired
        localStorage.clear();
        window.location.href = '/login.html';
        return;
      }
      if (!res.ok) throw new Error('failed')
      const data = await res.json()
      setTickets(data.reverse())
      if (filter) setActiveFilter(filter);
    } catch (e) {
      console.error('Failed to load tickets', e)
    } finally {
      setLoading(false)
    }
  }

  function handleLogout() {
    localStorage.clear();
    window.location.href = '/login.html';
  }

  return (
    <div className="agent-app">
      <header className="site-header">
        <div className="container header-inner">
          <div className="brand">🎫 AI Helpdesk - Admin</div>
          <div className="header-actions">
            <div className="meta">Logged in as: <strong>{username}</strong></div>
            <div className="auth-buttons">
              <button className="btn secondary" onClick={handleLogout}>Logout</button>
            </div>
          </div>
        </div>
      </header>

      <main className="container admin-dashboard">
        <aside className="sidebar card">
          <div className="sidebar-top">
            <button className="btn" onClick={() => alert('Create ticket - demo')}>+ New ticket</button>
          </div>
          <nav className="nav">
            <a className={`nav-item ${activeFilter === 'all' ? 'active' : ''}`} onClick={() => loadTickets('all')}>All tickets</a>
            <a className={`nav-item ${activeFilter === 'unassigned' ? 'active' : ''}`} onClick={() => loadTickets('unassigned')}>Unassigned tickets</a>
            <a className={`nav-item ${activeFilter === 'my-tickets' ? 'active' : ''}`} onClick={() => loadTickets('my-tickets')}>My open tickets</a>
            <hr />
            <a className={`nav-item ${activeFilter === 'open' ? 'active' : ''}`} onClick={() => loadTickets('open')}>Open</a>
            <a className={`nav-item ${activeFilter === 'pending' ? 'active' : ''}`} onClick={() => loadTickets('pending')}>Pending</a>
            <a className={`nav-item ${activeFilter === 'solved' ? 'active' : ''}`} onClick={() => loadTickets('solved')}>Solved</a>
            <a className={`nav-item ${activeFilter === 'closed' ? 'active' : ''}`} onClick={() => loadTickets('closed')}>Closed</a>
            <hr />
            <a className={`nav-item ${activeFilter === 'spam' ? 'active' : ''}`} onClick={() => loadTickets('spam')}>Spam</a>
          </nav>
        </aside>

        <section className="tickets-panel">
          <div className="tickets-header card">
            <div className="tickets-title">All tickets</div>
            <div className="tickets-actions">
              <button className="btn secondary" onClick={() => loadTickets()}>Refresh</button>
            </div>
          </div>

          <div className="tickets-card card">
            <div id="tickets-table" className="tickets-table">
              {loading && <div className="loading">Loading...</div>}
              {!loading && tickets.length === 0 && <div className="loading">No tickets</div>}
              {!loading && tickets.map(t => (
                <div key={t.id} className="ticket-row">
                  <div className="c avatar">{(t.reporter||'U').split(/[_\-\.\s]/).map(s=>s[0]||'').slice(0,2).join('').toUpperCase()}</div>
                  <div className="c requester"><div className="name">{t.reporter}</div><div className="email small">{t.reporter}@example.com</div></div>
                  <div className="c subject">{(t.message||'').split('\n')[0].slice(0,60)}</div>
                  <div className="c assignee">{t.assignee || 'Unassigned'}</div>
                  <div className="c status"><span className={`status-badge ${t.status||'open'}`}>{(t.status||'open').charAt(0).toUpperCase()+(t.status||'open').slice(1)}</span></div>
                  <div className="c last small">{t.updated_at || t.created_at || 'just now'}</div>
                  <div className="c actions"><button onClick={() => setSelected(t.id)} className="view btn secondary">Open</button></div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>

      {selected !== null && <TicketModal ticketId={selected} onClose={() => { setSelected(null); loadTickets(); }} />}
    </div>
  )
}
