"""
Intelligent Ticket Routing Service

Routes tickets to appropriate agents based on:
- Category/domain matching
- Agent specialization
- Current workload balancing
- Agent availability
- Priority-based assignment

This ensures optimal ticket distribution and faster resolution times.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
from typing import Optional, List, Dict
from sqlmodel import Session, select, func
from datetime import datetime, timedelta

from ..models import User, Ticket


class TicketRouter:
    """Smart ticket routing and load balancing engine"""
    
    # Domain mapping for category-to-agent routing
    CATEGORY_TO_DOMAIN = {
        "password": "IT",
        "network": "Network",
        "vpn": "Network",
        "wifi": "Network",
        "hardware": "Hardware",
        "software": "Software",
        "email": "IT",
        "printer": "Hardware",
        "laptop": "Hardware",
        "desktop": "Hardware",
        "server": "IT",
        "database": "Software",
        "application": "Software",
        "it": "IT",
    }
    
    def __init__(self, session: Session):
        self.session = session
    
    def assign_ticket(
        self,
        category: Optional[str],
        severity: str,
        priority_score: float
    ) -> Optional[str]:
        """
        Assign ticket to best available agent
        
        Args:
            category: Ticket category
            severity: Severity level (low, medium, high, critical)
            priority_score: Computed priority score
            
        Returns:
            Agent username if assigned, None if no suitable agent
        """
        # Determine target domain
        target_domain = self._get_domain_for_category(category)
        
        # Get available agents for this domain
        agents = self._get_available_agents(target_domain)
        
        if not agents:
            # Fallback: try to find general agent
            agents = self._get_available_agents("General")
        
        if not agents:
            return None
        
        # Apply load balancing
        best_agent = self._select_best_agent(agents, severity, priority_score)
        
        return best_agent.username if best_agent else None
    
    def _get_domain_for_category(self, category: Optional[str]) -> str:
        """Map category to agent domain"""
        if not category:
            return "General"
        
        category_lower = category.lower()
        return self.CATEGORY_TO_DOMAIN.get(category_lower, "General")
    
    def _get_available_agents(self, domain: str) -> List[User]:
        """Get all agents for a specific domain"""
        statement = (
            select(User)
            .where(User.role == "agent")
            .where(User.domain == domain)
            .where(User.disabled == False)
        )
        agents = self.session.exec(statement).all()
        return list(agents)
    
    def _select_best_agent(
        self,
        agents: List[User],
        severity: str,
        priority_score: float
    ) -> Optional[User]:
        """
        Select best agent using workload balancing
        
        Algorithm:
        1. Calculate current workload for each agent
        2. Prefer agents with fewer open tickets
        3. Consider recent activity (agents who haven't been assigned recently)
        4. For high priority tickets, prefer less busy agents
        """
        if not agents:
            return None
        
        if len(agents) == 1:
            return agents[0]
        
        # Calculate workload scores for each agent
        agent_scores = []
        
        for agent in agents:
            # Count open/in_progress tickets assigned to this agent
            open_tickets = self.session.exec(
                select(func.count(Ticket.id))
                .where(Ticket.assignee == agent.username)
                .where(Ticket.status.in_(["open", "in_progress", "pending"]))
            ).one()
            
            # Count recent tickets (last 24 hours) for recency
            day_ago = datetime.utcnow() - timedelta(hours=24)
            recent_tickets = self.session.exec(
                select(func.count(Ticket.id))
                .where(Ticket.assignee == agent.username)
                .where(Ticket.created_at >= day_ago)
            ).one()
            
            # Calculate workload score (lower is better)
            # Weight open tickets more heavily
            workload_score = (open_tickets * 2.0) + (recent_tickets * 0.5)
            
            agent_scores.append({
                "agent": agent,
                "score": workload_score,
                "open_tickets": open_tickets
            })
        
        # Sort by workload score (ascending - prefer less busy agents)
        agent_scores.sort(key=lambda x: x["score"])
        
        # For high-priority tickets, always choose least busy agent
        if severity in ["critical", "high"] or priority_score > 75:
            return agent_scores[0]["agent"]
        
        # For medium/low priority, use round-robin among top 3 least busy
        # This provides better distribution
        top_agents = agent_scores[:min(3, len(agent_scores))]
        
        # Select agent with minimum recent assignments
        best = min(top_agents, key=lambda x: x["score"])
        return best["agent"]
    
    def reassign_ticket(
        self,
        ticket_id: int,
        new_assignee: Optional[str]
    ) -> bool:
        """
        Manually reassign ticket to different agent
        
        Args:
            ticket_id: ID of ticket to reassign
            new_assignee: Username of new agent (None to unassign)
            
        Returns:
            True if successful, False otherwise
        """
        ticket = self.session.get(Ticket, ticket_id)
        if not ticket:
            return False
        
        # Validate new assignee exists and is an agent
        if new_assignee:
            agent = self.session.get(User, new_assignee)
            if not agent or agent.role not in ("agent", "admin"):
                return False
        
        ticket.assignee = new_assignee
        self.session.add(ticket)
        self.session.commit()
        
        return True
    
    def get_agent_workload_stats(self) -> List[Dict]:
        """
        Get workload statistics for all agents
        
        Returns:
            List of dicts with agent stats (username, domain, open_tickets, total_tickets)
        """
        agents = self.session.exec(
            select(User).where(User.role == "agent")
        ).all()
        
        stats = []
        for agent in agents:
            open_count = self.session.exec(
                select(func.count(Ticket.id))
                .where(Ticket.assignee == agent.username)
                .where(Ticket.status.in_(["open", "in_progress", "pending"]))
            ).one()
            
            total_count = self.session.exec(
                select(func.count(Ticket.id))
                .where(Ticket.assignee == agent.username)
            ).one()
            
            stats.append({
                "username": agent.username,
                "full_name": agent.full_name,
                "domain": agent.domain,
                "open_tickets": open_count,
                "total_tickets": total_count
            })
        
        return stats

