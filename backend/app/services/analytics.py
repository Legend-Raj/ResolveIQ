"""
Analytics and Reporting Service

Provides ticket analytics and metrics including:
- Ticket volume over time
- Resolution time statistics
- Category distribution
- Agent performance metrics
- Status breakdowns
- Trend analysis

Useful for dashboard visualizations and system insights.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlmodel import Session, select, func
from collections import defaultdict

from ..models import Ticket, TicketMessage, User


class AnalyticsService:
    """Analytics and metrics computation engine"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_ticket_volume_stats(
        self,
        days: int = 7
    ) -> Dict:
        """
        Get ticket volume statistics for the past N days
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict with daily counts and total
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get all tickets in date range
        tickets = self.session.exec(
            select(Ticket)
            .where(Ticket.created_at >= cutoff_date)
        ).all()
        
        # Group by date
        daily_counts = defaultdict(int)
        for ticket in tickets:
            date_str = ticket.created_at.strftime("%Y-%m-%d")
            daily_counts[date_str] += 1
        
        # Fill in missing dates with 0
        current_date = cutoff_date.date()
        end_date = datetime.utcnow().date()
        complete_daily = {}
        
        while current_date <= end_date:
            date_str = current_date.strftime("%Y-%m-%d")
            complete_daily[date_str] = daily_counts.get(date_str, 0)
            current_date += timedelta(days=1)
        
        return {
            "period_days": days,
            "total_tickets": len(tickets),
            "daily_counts": complete_daily,
            "average_per_day": len(tickets) / days if days > 0 else 0
        }
    
    def get_category_distribution(self) -> Dict[str, int]:
        """
        Get ticket distribution by category
        
        Returns:
            Dict mapping category to count
        """
        tickets = self.session.exec(select(Ticket)).all()
        
        category_counts = defaultdict(int)
        for ticket in tickets:
            category = ticket.category or "Uncategorized"
            category_counts[category] += 1
        
        return dict(category_counts)
    
    def get_status_distribution(self) -> Dict[str, int]:
        """
        Get ticket distribution by status
        
        Returns:
            Dict mapping status to count
        """
        tickets = self.session.exec(select(Ticket)).all()
        
        status_counts = defaultdict(int)
        for ticket in tickets:
            status = ticket.status or "open"
            status_counts[status] += 1
        
        return dict(status_counts)
    
    def get_severity_distribution(self) -> Dict[str, int]:
        """
        Get ticket distribution by severity
        
        Returns:
            Dict mapping severity to count
        """
        tickets = self.session.exec(select(Ticket)).all()
        
        severity_counts = defaultdict(int)
        for ticket in tickets:
            severity = ticket.severity or "medium"
            severity_counts[severity] += 1
        
        return dict(severity_counts)
    
    def get_resolution_time_stats(self) -> Dict:
        """
        Calculate resolution time statistics for resolved/closed tickets
        
        Returns:
            Dict with avg, min, max resolution times in hours
        """
        resolved_tickets = self.session.exec(
            select(Ticket)
            .where(Ticket.status.in_(["resolved", "closed"]))
            .where(Ticket.updated_at.isnot(None))
        ).all()
        
        if not resolved_tickets:
            return {
                "count": 0,
                "average_hours": 0,
                "min_hours": 0,
                "max_hours": 0
            }
        
        resolution_times = []
        for ticket in resolved_tickets:
            if ticket.updated_at and ticket.created_at:
                delta = ticket.updated_at - ticket.created_at
                hours = delta.total_seconds() / 3600
                resolution_times.append(hours)
        
        if not resolution_times:
            return {
                "count": 0,
                "average_hours": 0,
                "min_hours": 0,
                "max_hours": 0
            }
        
        return {
            "count": len(resolution_times),
            "average_hours": round(sum(resolution_times) / len(resolution_times), 2),
            "min_hours": round(min(resolution_times), 2),
            "max_hours": round(max(resolution_times), 2)
        }
    
    def get_agent_performance_stats(self) -> List[Dict]:
        """
        Get performance statistics for each agent
        
        Returns:
            List of dicts with agent metrics
        """
        agents = self.session.exec(
            select(User).where(User.role == "agent")
        ).all()
        
        stats = []
        for agent in agents:
            # Get all tickets assigned to this agent
            agent_tickets = self.session.exec(
                select(Ticket).where(Ticket.assignee == agent.username)
            ).all()
            
            total_tickets = len(agent_tickets)
            
            # Count by status
            open_count = sum(1 for t in agent_tickets if t.status in ["open", "in_progress", "pending"])
            resolved_count = sum(1 for t in agent_tickets if t.status in ["resolved", "closed"])
            
            # Calculate average resolution time for this agent
            resolution_times = []
            for ticket in agent_tickets:
                if ticket.status in ["resolved", "closed"] and ticket.updated_at and ticket.created_at:
                    delta = ticket.updated_at - ticket.created_at
                    hours = delta.total_seconds() / 3600
                    resolution_times.append(hours)
            
            avg_resolution_time = (
                round(sum(resolution_times) / len(resolution_times), 2)
                if resolution_times else 0
            )
            
            stats.append({
                "username": agent.username,
                "full_name": agent.full_name,
                "domain": agent.domain,
                "total_tickets": total_tickets,
                "open_tickets": open_count,
                "resolved_tickets": resolved_count,
                "average_resolution_hours": avg_resolution_time
            })
        
        return stats
    
    def get_dashboard_summary(self) -> Dict:
        """
        Get comprehensive dashboard summary with key metrics
        
        Returns:
            Dict with various analytics for dashboard display
        """
        # Overall ticket counts
        all_tickets = self.session.exec(select(Ticket)).all()
        total_tickets = len(all_tickets)
        
        open_tickets = sum(1 for t in all_tickets if t.status in ["open", "in_progress", "pending"])
        resolved_tickets = sum(1 for t in all_tickets if t.status in ["resolved", "closed"])
        spam_tickets = sum(1 for t in all_tickets if t.is_spam)
        
        # Recent tickets (last 24 hours)
        day_ago = datetime.utcnow() - timedelta(hours=24)
        recent_tickets = sum(1 for t in all_tickets if t.created_at >= day_ago)
        
        # Resolution rate
        resolution_rate = (
            round((resolved_tickets / total_tickets) * 100, 1)
            if total_tickets > 0 else 0
        )
        
        return {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "resolved_tickets": resolved_tickets,
            "spam_tickets": spam_tickets,
            "recent_tickets_24h": recent_tickets,
            "resolution_rate_percent": resolution_rate,
            "category_distribution": self.get_category_distribution(),
            "status_distribution": self.get_status_distribution(),
            "severity_distribution": self.get_severity_distribution(),
            "resolution_time_stats": self.get_resolution_time_stats()
        }
    
    def get_ticket_trends(self, days: int = 30) -> Dict:
        """
        Analyze ticket trends over time
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Trend data including growth rates and patterns
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        tickets = self.session.exec(
            select(Ticket).where(Ticket.created_at >= cutoff_date)
        ).all()
        
        # Split into two halves for trend comparison
        midpoint = datetime.utcnow() - timedelta(days=days//2)
        
        first_half = sum(1 for t in tickets if t.created_at < midpoint)
        second_half = sum(1 for t in tickets if t.created_at >= midpoint)
        
        # Calculate growth rate
        growth_rate = (
            round(((second_half - first_half) / first_half) * 100, 1)
            if first_half > 0 else 0
        )
        
        return {
            "period_days": days,
            "first_half_count": first_half,
            "second_half_count": second_half,
            "growth_rate_percent": growth_rate,
            "trend": "increasing" if growth_rate > 10 else "decreasing" if growth_rate < -10 else "stable"
        }

