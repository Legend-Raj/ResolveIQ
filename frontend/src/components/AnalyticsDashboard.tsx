/**
 * Analytics Dashboard Component
 * 
 * Displays comprehensive ticket analytics and metrics for agents
 * Includes charts, statistics, and performance indicators
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

import React, { useEffect, useState } from 'react';
import { api } from '../api';
import type { AnalyticsSummary, AgentPerformance, VolumeStats } from '../types';

export default function AnalyticsDashboard() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [agentPerf, setAgentPerf] = useState<AgentPerformance[]>([]);
  const [volumeStats, setVolumeStats] = useState<VolumeStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  async function loadAnalytics() {
    setLoading(true);
    try {
      const [summaryData, perfData, volumeData] = await Promise.all([
        api.getDashboardAnalytics(),
        api.getAgentPerformance(),
        api.getVolumeStats(7)
      ]);
      
      setSummary(summaryData);
      setAgentPerf(perfData);
      setVolumeStats(volumeData);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="analytics-loading">
        <div className="spinner"></div>
        <p>Loading analytics...</p>
      </div>
    );
  }

  if (!summary) {
    return <div className="analytics-error">Failed to load analytics data</div>;
  }

  return (
    <div className="analytics-dashboard">
      <div className="analytics-header">
        <h2>📊 Analytics Dashboard</h2>
        <button onClick={loadAnalytics} className="btn-refresh">
          🔄 Refresh
        </button>
      </div>

      {/* Key Metrics */}
      <div className="metrics-grid">
        <div className="metric-card">
          <div className="metric-icon">🎫</div>
          <div className="metric-content">
            <div className="metric-value">{summary.total_tickets}</div>
            <div className="metric-label">Total Tickets</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">⏳</div>
          <div className="metric-content">
            <div className="metric-value">{summary.open_tickets}</div>
            <div className="metric-label">Open Tickets</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">✅</div>
          <div className="metric-content">
            <div className="metric-value">{summary.resolved_tickets}</div>
            <div className="metric-label">Resolved</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">📈</div>
          <div className="metric-content">
            <div className="metric-value">{summary.resolution_rate_percent}%</div>
            <div className="metric-label">Resolution Rate</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">🕒</div>
          <div className="metric-content">
            <div className="metric-value">{summary.resolution_time_stats.average_hours.toFixed(1)}h</div>
            <div className="metric-label">Avg Resolution Time</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">🚫</div>
          <div className="metric-content">
            <div className="metric-value">{summary.spam_tickets}</div>
            <div className="metric-label">Spam Filtered</div>
          </div>
        </div>
      </div>

      {/* Category Distribution */}
      <div className="chart-section">
        <h3>Tickets by Category</h3>
        <div className="distribution-chart">
          {Object.entries(summary.category_distribution).map(([category, count]) => {
            const percentage = (count / summary.total_tickets) * 100;
            return (
              <div key={category} className="chart-bar-item">
                <div className="chart-label">
                  <span className="label-text">{category}</span>
                  <span className="label-count">{count}</span>
                </div>
                <div className="chart-bar">
                  <div 
                    className={`chart-bar-fill category-${category.toLowerCase()}`}
                    style={{ width: `${percentage}%` }}
                  ></div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Severity Distribution */}
      <div className="chart-section">
        <h3>Tickets by Severity</h3>
        <div className="severity-grid">
          {Object.entries(summary.severity_distribution).map(([severity, count]) => (
            <div key={severity} className={`severity-card severity-${severity}`}>
              <div className="severity-count">{count}</div>
              <div className="severity-label">{severity}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Volume Trend */}
      {volumeStats && (
        <div className="chart-section">
          <h3>Ticket Volume (Last 7 Days)</h3>
          <div className="volume-chart">
            {Object.entries(volumeStats.daily_counts).map(([date, count]) => {
              const maxCount = Math.max(...Object.values(volumeStats.daily_counts));
              const height = maxCount > 0 ? (count / maxCount) * 100 : 0;
              const dateLabel = new Date(date).toLocaleDateString('en-US', { 
                month: 'short', 
                day: 'numeric' 
              });
              
              return (
                <div key={date} className="volume-bar-item">
                  <div className="volume-bar">
                    <div 
                      className="volume-bar-fill"
                      style={{ height: `${height}%` }}
                      title={`${count} tickets`}
                    ></div>
                  </div>
                  <div className="volume-label">{dateLabel}</div>
                  <div className="volume-count">{count}</div>
                </div>
              );
            })}
          </div>
          <div className="volume-summary">
            <span>Average: {volumeStats.average_per_day.toFixed(1)} tickets/day</span>
          </div>
        </div>
      )}

      {/* Agent Performance */}
      <div className="chart-section">
        <h3>Agent Performance</h3>
        <div className="agent-performance-table">
          <table>
            <thead>
              <tr>
                <th>Agent</th>
                <th>Domain</th>
                <th>Total</th>
                <th>Open</th>
                <th>Resolved</th>
                <th>Avg Resolution</th>
              </tr>
            </thead>
            <tbody>
              {agentPerf.map((agent) => (
                <tr key={agent.username}>
                  <td>
                    <div className="agent-name">
                      <div className="agent-avatar">{agent.full_name?.charAt(0) || 'A'}</div>
                      <span>{agent.full_name}</span>
                    </div>
                  </td>
                  <td><span className="domain-badge">{agent.domain}</span></td>
                  <td>{agent.total_tickets}</td>
                  <td><span className="status-badge status-open">{agent.open_tickets}</span></td>
                  <td><span className="status-badge status-resolved">{agent.resolved_tickets}</span></td>
                  <td>{agent.average_resolution_hours.toFixed(1)}h</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

