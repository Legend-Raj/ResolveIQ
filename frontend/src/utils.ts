/**
 * Utility Functions
 * 
 * Common helper functions for formatting, date handling, and UI utilities
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

import type { Ticket } from './types';

/**
 * Format date to relative time (e.g., "2 hours ago")
 */
export function formatRelativeTime(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return 'just now';
  if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
  if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
  
  return date.toLocaleDateString();
}

/**
 * Format date to readable string
 */
export function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

/**
 * Get status badge color class
 */
export function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    open: 'status-open',
    in_progress: 'status-progress',
    pending: 'status-pending',
    resolved: 'status-resolved',
    closed: 'status-closed',
    spam: 'status-spam'
  };
  return colors[status] || 'status-default';
}

/**
 * Get severity badge color class
 */
export function getSeverityColor(severity: string | null): string {
  if (!severity) return 'severity-default';
  
  const colors: Record<string, string> = {
    low: 'severity-low',
    medium: 'severity-medium',
    high: 'severity-high',
    critical: 'severity-critical'
  };
  return colors[severity] || 'severity-default';
}

/**
 * Get user initials for avatar
 */
export function getUserInitials(username: string): string {
  return username
    .split(/[_\-\.\s]/)
    .map(part => part[0] || '')
    .slice(0, 2)
    .join('')
    .toUpperCase();
}

/**
 * Truncate text with ellipsis
 */
export function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength).trim() + '...';
}

/**
 * Calculate priority color based on score
 */
export function getPriorityColor(score: number): string {
  if (score >= 80) return 'priority-critical';
  if (score >= 60) return 'priority-high';
  if (score >= 40) return 'priority-medium';
  return 'priority-low';
}

/**
 * Sort tickets by priority and date
 */
export function sortTicketsByPriority(tickets: Ticket[]): Ticket[] {
  return [...tickets].sort((a, b) => {
    // Sort by priority score (descending), then by date (newest first)
    const priorityDiff = (b.priority_score || 50) - (a.priority_score || 50);
    if (priorityDiff !== 0) return priorityDiff;
    
    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime();
  });
}

/**
 * Validate email format
 */
export function isValidEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

/**
 * Get category icon/emoji
 */
export function getCategoryIcon(category: string | null): string {
  const icons: Record<string, string> = {
    IT: '🔐',
    Network: '🌐',
    Hardware: '💻',
    Software: '📦',
    spam: '🚫'
  };
  return icons[category || ''] || '📌';
}

