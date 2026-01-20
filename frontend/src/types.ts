/**
 * TypeScript Type Definitions
 * 
 * Centralized type definitions for ResolveIQ frontend
 * Ensures type safety across components
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

export interface User {
  username: string;
  role: 'employee' | 'agent' | 'admin';
  full_name?: string;
  domain?: string;
}

export interface Ticket {
  id: number;
  reporter: string;
  message: string;
  status: 'open' | 'in_progress' | 'pending' | 'resolved' | 'closed' | 'spam';
  category: string | null;
  severity: 'low' | 'medium' | 'high' | 'critical' | null;
  priority_score?: number;
  assignee: string | null;
  is_spam: boolean;
  created_at: string;
  updated_at: string | null;
}

export interface TicketMessage {
  id: number;
  ticket_id: number;
  sender: string;
  message: string;
  created_at: string;
}

export interface ChatResponse {
  resolved: boolean;
  reply: string;
  confidence: number;
  ticket_id?: number;
  category?: string;
  severity?: string;
}

export interface AnalyticsSummary {
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  spam_tickets: number;
  recent_tickets_24h: number;
  resolution_rate_percent: number;
  category_distribution: Record<string, number>;
  status_distribution: Record<string, number>;
  severity_distribution: Record<string, number>;
  resolution_time_stats: {
    count: number;
    average_hours: number;
    min_hours: number;
    max_hours: number;
  };
}

export interface AgentPerformance {
  username: string;
  full_name: string;
  domain: string;
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  average_resolution_hours: number;
}

export interface VolumeStats {
  period_days: number;
  total_tickets: number;
  daily_counts: Record<string, number>;
  average_per_day: number;
}

