/**
 * Agent Dashboard Component
 * 
 * Main dashboard for agents to view and manage tickets
 * Features: ticket list, filtering, analytics, ticket details modal
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

import React, { useEffect, useState } from 'react';
import { api } from '../api';
import type { Ticket } from '../types';
import { formatRelativeTime, getStatusColor, getSeverityColor, getUserInitials, truncate, getCategoryIcon } from '../utils';
import TicketModal from './TicketModal';
import AnalyticsDashboard from './AnalyticsDashboard';

type ViewMode = 'tickets' | 'analytics';
type FilterType = 'all' | 'unassigned' | 'my-tickets' | 'open' | 'in_progress' | 'pending' | 'resolved' | 'closed' | 'spam';

export default function AgentDashboard() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedTicketId, setSelectedTicketId] = useState<number | null>(null);
  const [username, setUsername] = useState<string>('Agent');
  const [activeFilter, setActiveFilter] = useState<FilterType>('all');
  const [viewMode, setViewMode] = useState<ViewMode>('tickets');
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    const user = localStorage.getItem('username') || 'Agent';
    setUsername(user);
    loadTickets();
  }, []);

  async function loadTickets(filter?: FilterType) {
    setLoading(true);
    try {
      const filterType = filter || activeFilter;
      
      let filters: any = {};
      
      switch (filterType) {
        case 'unassigned':
          filters.assignee = 'unassigned';
          break;
        case 'my-tickets':
          filters.my_tickets = true;
          break;
        case 'open':
        case 'in_progress':
        case 'pending':
        case 'resolved':
        case 'closed':
          filters.status = filterType;
          break;
        case 'spam':
          filters.is_spam = true;
          break;
      }
      
      const data = await api.getTickets(filters);
      setTickets(data.reverse());
      
      if (filter) setActiveFilter(filter);
    } catch (error) {
      console.error('Failed to load tickets:', error);
    } finally {
      setLoading(false);
    }
  }

  function handleLogout() {
    localStorage.clear();
    window.location.href = '/login.html';
  }

  function handleTicketClose() {
    setSelectedTicketId(null);
    loadTickets();
  }

  // Filter tickets by search query
  const filteredTickets = searchQuery
    ? tickets.filter(t => 
        t.message.toLowerCase().includes(searchQuery.toLowerCase()) ||
        t.reporter.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (t.category && t.category.toLowerCase().includes(searchQuery.toLowerCase()))
      )
    : tickets;

  return (
    <div className="agent-dashboard">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-left">
          <div className="brand-logo">
            <span className="logo-icon">🎯</span>
            <h1 className="dashboard-title">ResolveIQ</h1>
          </div>
          <div className="header-subtitle">Intelligent Support Resolution</div>
        </div>
        <div className="header-right">
          <span className="user-info">
            <span className="user-avatar">{getUserInitials(username)}</span>
            <span className="user-name">{username}</span>
          </span>
          <button onClick={handleLogout} className="btn btn-secondary">
            Logout
          </button>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="dashboard-nav">
        <button
          className={`nav-tab ${viewMode === 'tickets' ? 'active' : ''}`}
          onClick={() => setViewMode('tickets')}
        >
          📋 Tickets
        </button>
        <button
          className={`nav-tab ${viewMode === 'analytics' ? 'active' : ''}`}
          onClick={() => setViewMode('analytics')}
        >
          📊 Analytics
        </button>
      </nav>

      {/* Main Content */}
      <div className="dashboard-content">
        {viewMode === 'analytics' ? (
          <AnalyticsDashboard />
        ) : (
          <div className="tickets-view">
            {/* Sidebar Filters */}
            <aside className="filters-sidebar">
              <div className="filter-section">
                <h3>Filters</h3>
                <div className="filter-list">
                  <button
                    className={`filter-item ${activeFilter === 'all' ? 'active' : ''}`}
                    onClick={() => loadTickets('all')}
                  >
                    <span className="filter-icon">📂</span>
                    <span className="filter-label">All Tickets</span>
                  </button>
                  
                  <button
                    className={`filter-item ${activeFilter === 'unassigned' ? 'active' : ''}`}
                    onClick={() => loadTickets('unassigned')}
                  >
                    <span className="filter-icon">🆕</span>
                    <span className="filter-label">Unassigned</span>
                  </button>
                  
                  <button
                    className={`filter-item ${activeFilter === 'my-tickets' ? 'active' : ''}`}
                    onClick={() => loadTickets('my-tickets')}
                  >
                    <span className="filter-icon">👤</span>
                    <span className="filter-label">My Tickets</span>
                  </button>
                </div>
              </div>

              <div className="filter-section">
                <h3>By Status</h3>
                <div className="filter-list">
                  {(['open', 'in_progress', 'pending', 'resolved', 'closed'] as FilterType[]).map(status => (
                    <button
                      key={status}
                      className={`filter-item ${activeFilter === status ? 'active' : ''}`}
                      onClick={() => loadTickets(status)}
                    >
                      <span className={`status-dot ${getStatusColor(status)}`}></span>
                      <span className="filter-label">
                        {status.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}
                      </span>
                    </button>
                  ))}
                  
                  <button
                    className={`filter-item ${activeFilter === 'spam' ? 'active' : ''}`}
                    onClick={() => loadTickets('spam')}
                  >
                    <span className="filter-icon">🚫</span>
                    <span className="filter-label">Spam</span>
                  </button>
                </div>
              </div>

              <div className="filter-actions">
                <button onClick={() => loadTickets()} className="btn btn-block">
                  🔄 Refresh
                </button>
              </div>
            </aside>

            {/* Tickets Panel */}
            <section className="tickets-panel">
              {/* Tickets Header */}
              <div className="tickets-header">
                <div className="header-info">
                  <h2>
                    {activeFilter === 'all' && 'All Tickets'}
                    {activeFilter === 'unassigned' && 'Unassigned Tickets'}
                    {activeFilter === 'my-tickets' && 'My Tickets'}
                    {!['all', 'unassigned', 'my-tickets'].includes(activeFilter) && 
                      activeFilter.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())
                    }
                  </h2>
                  <span className="ticket-count">{filteredTickets.length} tickets</span>
                </div>
                
                <div className="header-actions">
                  <input
                    type="text"
                    placeholder="Search tickets..."
                    className="search-input"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>
              </div>

              {/* Tickets List */}
              <div className="tickets-list">
                {loading ? (
                  <div className="tickets-loading">
                    <div className="spinner"></div>
                    <p>Loading tickets...</p>
                  </div>
                ) : filteredTickets.length === 0 ? (
                  <div className="tickets-empty">
                    <div className="empty-icon">📭</div>
                    <p>No tickets found</p>
                  </div>
                ) : (
                  filteredTickets.map(ticket => (
                    <div 
                      key={ticket.id} 
                      className="ticket-card"
                      onClick={() => setSelectedTicketId(ticket.id)}
                    >
                      <div className="ticket-header">
                        <div className="ticket-id">#{ticket.id}</div>
                        <div className="ticket-badges">
                          <span className={`status-badge ${getStatusColor(ticket.status)}`}>
                            {ticket.status.replace('_', ' ')}
                          </span>
                          {ticket.severity && (
                            <span className={`severity-badge ${getSeverityColor(ticket.severity)}`}>
                              {ticket.severity}
                            </span>
                          )}
                          {ticket.priority_score && ticket.priority_score > 75 && (
                            <span className="priority-badge">🔥 High Priority</span>
                          )}
                        </div>
                      </div>

                      <div className="ticket-content">
                        <div className="ticket-reporter">
                          <span className="reporter-avatar">{getUserInitials(ticket.reporter)}</span>
                          <span className="reporter-name">{ticket.reporter}</span>
                        </div>

                        <div className="ticket-message">
                          {getCategoryIcon(ticket.category)} {truncate(ticket.message, 120)}
                        </div>

                        <div className="ticket-meta">
                          {ticket.category && (
                            <span className="meta-item">
                              <span className="meta-label">Category:</span> {ticket.category}
                            </span>
                          )}
                          {ticket.assignee && (
                            <span className="meta-item">
                              <span className="meta-label">Assigned:</span> {ticket.assignee}
                            </span>
                          )}
                          <span className="meta-item meta-time">
                            {formatRelativeTime(ticket.created_at)}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </section>
          </div>
        )}
      </div>

      {/* Ticket Modal */}
      {selectedTicketId !== null && (
        <TicketModal 
          ticketId={selectedTicketId} 
          onClose={handleTicketClose}
        />
      )}
    </div>
  );
}
