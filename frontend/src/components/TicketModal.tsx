/**
 * Ticket Modal Component
 * 
 * Displays full ticket details with message thread and actions
 * Allows agents to update status and reply to tickets
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

import React, { useEffect, useState } from 'react';
import { api } from '../api';
import type { Ticket, TicketMessage } from '../types';
import { formatDate, getStatusColor, getSeverityColor, getUserInitials, getCategoryIcon } from '../utils';

interface TicketModalProps {
  ticketId: number;
  onClose: () => void;
}

export default function TicketModal({ ticketId, onClose }: TicketModalProps) {
  const [ticket, setTicket] = useState<Ticket | null>(null);
  const [messages, setMessages] = useState<TicketMessage[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);

  useEffect(() => {
    loadTicketData();
  }, [ticketId]);

  async function loadTicketData() {
    setLoading(true);
    try {
      const [ticketData, messagesData] = await Promise.all([
        api.getTicket(ticketId),
        api.getTicketMessages(ticketId)
      ]);
      setTicket(ticketData);
      setMessages(messagesData);
    } catch (error) {
      console.error('Failed to load ticket:', error);
    } finally {
      setLoading(false);
    }
  }

  async function handleSendMessage() {
    if (!newMessage.trim() || sending) return;

    setSending(true);
    try {
      await api.addTicketMessage(ticketId, newMessage);
      setNewMessage('');
      await loadTicketData();
    } catch (error) {
      console.error('Failed to send message:', error);
      alert('Failed to send message');
    } finally {
      setSending(false);
    }
  }

  async function handleStatusChange(newStatus: string) {
    if (!ticket) return;

    try {
      await api.updateTicket(ticketId, { status: newStatus });
      await loadTicketData();
    } catch (error) {
      console.error('Failed to update status:', error);
      alert('Failed to update status');
    }
  }

  if (loading) {
    return (
      <div className="modal-overlay" onClick={onClose}>
        <div className="modal-content modal-loading" onClick={(e) => e.stopPropagation()}>
          <div className="spinner"></div>
          <p>Loading ticket...</p>
        </div>
      </div>
    );
  }

  if (!ticket) {
    return (
      <div className="modal-overlay" onClick={onClose}>
        <div className="modal-content modal-error" onClick={(e) => e.stopPropagation()}>
          <p>Failed to load ticket</p>
          <button onClick={onClose} className="btn">Close</button>
        </div>
      </div>
    );
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content ticket-modal" onClick={(e) => e.stopPropagation()}>
        {/* Modal Header */}
        <div className="modal-header">
          <div className="header-left">
            <h2>
              {getCategoryIcon(ticket.category)} Ticket #{ticket.id}
            </h2>
            <div className="ticket-badges">
              <span className={`status-badge ${getStatusColor(ticket.status)}`}>
                {ticket.status.replace('_', ' ')}
              </span>
              {ticket.severity && (
                <span className={`severity-badge ${getSeverityColor(ticket.severity)}`}>
                  {ticket.severity}
                </span>
              )}
              {ticket.category && (
                <span className="category-badge">{ticket.category}</span>
              )}
            </div>
          </div>
          <button onClick={onClose} className="btn-close">✕</button>
        </div>

        {/* Ticket Info */}
        <div className="ticket-info">
          <div className="info-row">
            <div className="info-item">
              <span className="info-label">Reporter:</span>
              <span className="info-value">
                <span className="user-avatar-small">{getUserInitials(ticket.reporter)}</span>
                {ticket.reporter}
              </span>
            </div>
            
            {ticket.assignee && (
              <div className="info-item">
                <span className="info-label">Assigned to:</span>
                <span className="info-value">
                  <span className="user-avatar-small">{getUserInitials(ticket.assignee)}</span>
                  {ticket.assignee}
                </span>
              </div>
            )}
          </div>

          <div className="info-row">
            <div className="info-item">
              <span className="info-label">Created:</span>
              <span className="info-value">{formatDate(ticket.created_at)}</span>
            </div>
            
            {ticket.updated_at && (
              <div className="info-item">
                <span className="info-label">Updated:</span>
                <span className="info-value">{formatDate(ticket.updated_at)}</span>
              </div>
            )}
          </div>

          {ticket.priority_score && (
            <div className="info-row">
              <div className="info-item">
                <span className="info-label">Priority Score:</span>
                <span className="info-value">
                  <span className="priority-score">{ticket.priority_score.toFixed(1)}/100</span>
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Status Actions */}
        <div className="ticket-actions">
          <span className="actions-label">Change Status:</span>
          <div className="status-buttons">
            {['open', 'in_progress', 'pending', 'resolved', 'closed'].map(status => (
              <button
                key={status}
                className={`btn-status ${ticket.status === status ? 'active' : ''}`}
                onClick={() => handleStatusChange(status)}
                disabled={ticket.status === status}
              >
                {status.replace('_', ' ')}
              </button>
            ))}
          </div>
        </div>

        {/* Messages Thread */}
        <div className="messages-section">
          <h3>Conversation</h3>
          <div className="messages-list">
            {messages.map((msg) => (
              <div 
                key={msg.id} 
                className={`message ${msg.sender === ticket.reporter ? 'message-user' : 'message-agent'}`}
              >
                <div className="message-header">
                  <span className="message-sender">
                    <span className="sender-avatar">{getUserInitials(msg.sender)}</span>
                    {msg.sender}
                  </span>
                  <span className="message-time">{formatDate(msg.created_at)}</span>
                </div>
                <div className="message-content">{msg.message}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Reply Box */}
        <div className="reply-section">
          <textarea
            className="reply-input"
            placeholder="Type your reply..."
            value={newMessage}
            onChange={(e) => setNewMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && e.ctrlKey) {
                handleSendMessage();
              }
            }}
            rows={3}
          />
          <div className="reply-actions">
            <span className="reply-hint">Ctrl+Enter to send</span>
            <button 
              onClick={handleSendMessage}
              className="btn btn-primary"
              disabled={!newMessage.trim() || sending}
            >
              {sending ? 'Sending...' : '📤 Send Reply'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
