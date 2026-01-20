/**
 * API Client Module
 * 
 * Centralized API calls with error handling and type safety
 * Handles authentication, tickets, chat, and analytics
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

import type { Ticket, TicketMessage, ChatResponse, AnalyticsSummary, AgentPerformance, VolumeStats } from './types';

const API_BASE = 'http://127.0.0.1:8000';

class APIError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'APIError';
  }
}

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem('access_token');
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  };
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (response.status === 401) {
    // Unauthorized - clear session and redirect
    localStorage.clear();
    window.location.href = '/login.html';
    throw new APIError(401, 'Session expired');
  }
  
  if (!response.ok) {
    const errorText = await response.text();
    throw new APIError(response.status, errorText || `Request failed with status ${response.status}`);
  }
  
  return response.json();
}

export const api = {
  // Authentication
  async login(username: string, password: string) {
    const response = await fetch(`${API_BASE}/api/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    return handleResponse<{
      access_token: string;
      token_type: string;
      role: string;
      username: string;
    }>(response);
  },

  // Chat
  async sendMessage(message: string): Promise<ChatResponse> {
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ message })
    });
    return handleResponse<ChatResponse>(response);
  },

  // Tickets
  async getTickets(filters?: {
    status?: string;
    assignee?: string;
    is_spam?: boolean;
    my_tickets?: boolean;
  }): Promise<Ticket[]> {
    const params = new URLSearchParams();
    if (filters?.status) params.set('status', filters.status);
    if (filters?.assignee) params.set('assignee', filters.assignee);
    if (filters?.is_spam !== undefined) params.set('is_spam', String(filters.is_spam));
    if (filters?.my_tickets) params.set('my_tickets', 'true');

    const url = `${API_BASE}/api/tickets${params.toString() ? '?' + params.toString() : ''}`;
    const response = await fetch(url, { headers: getAuthHeaders() });
    return handleResponse<Ticket[]>(response);
  },

  async getTicket(id: number): Promise<Ticket> {
    const response = await fetch(`${API_BASE}/api/tickets/${id}`, {
      headers: getAuthHeaders()
    });
    return handleResponse<Ticket>(response);
  },

  async updateTicket(id: number, updates: Partial<Ticket>): Promise<Ticket> {
    const response = await fetch(`${API_BASE}/api/tickets/${id}`, {
      method: 'PATCH',
      headers: getAuthHeaders(),
      body: JSON.stringify(updates)
    });
    return handleResponse<Ticket>(response);
  },

  async getTicketMessages(ticketId: number): Promise<TicketMessage[]> {
    const response = await fetch(`${API_BASE}/api/tickets/${ticketId}/messages`, {
      headers: getAuthHeaders()
    });
    return handleResponse<TicketMessage[]>(response);
  },

  async addTicketMessage(ticketId: number, message: string): Promise<TicketMessage> {
    const response = await fetch(`${API_BASE}/api/tickets/${ticketId}/messages`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ message })
    });
    return handleResponse<TicketMessage>(response);
  },

  // Analytics
  async getDashboardAnalytics(): Promise<AnalyticsSummary> {
    const response = await fetch(`${API_BASE}/api/analytics/dashboard`, {
      headers: getAuthHeaders()
    });
    return handleResponse<AnalyticsSummary>(response);
  },

  async getVolumeStats(days: number = 7): Promise<VolumeStats> {
    const response = await fetch(`${API_BASE}/api/analytics/volume?days=${days}`, {
      headers: getAuthHeaders()
    });
    return handleResponse<VolumeStats>(response);
  },

  async getAgentPerformance(): Promise<AgentPerformance[]> {
    const response = await fetch(`${API_BASE}/api/analytics/agent-performance`, {
      headers: getAuthHeaders()
    });
    return handleResponse<AgentPerformance[]>(response);
  },

  async getTrends(days: number = 30) {
    const response = await fetch(`${API_BASE}/api/analytics/trends?days=${days}`, {
      headers: getAuthHeaders()
    });
    return handleResponse(response);
  },

  // Agent workload
  async getAgentWorkload() {
    const response = await fetch(`${API_BASE}/api/agents/workload`, {
      headers: getAuthHeaders()
    });
    return handleResponse(response);
  }
};

