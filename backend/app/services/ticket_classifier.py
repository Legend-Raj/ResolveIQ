"""
Intelligent Ticket Classification Service

Classifies tickets into categories and determines severity/priority using:
- Rule-based keyword matching
- Context analysis (urgent words, hardware failures)
- Multi-label classification (tickets can have multiple categories)
- Priority scoring algorithm

Future enhancements could include ML-based classification.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class ClassificationResult:
    """Result of ticket classification"""
    category: str
    severity: str
    priority_score: float
    confidence: float
    detected_keywords: List[str]
    subcategories: List[str]


class TicketClassifier:
    """Advanced ticket classification engine"""
    
    # Category definitions with weighted keywords
    CATEGORY_RULES = {
        "IT": {
            "keywords": {
                "password": 2.0, "reset": 1.5, "login": 2.0, "account": 1.5,
                "authentication": 2.0, "access": 1.5, "locked": 2.0,
                "forgot": 1.5, "credential": 2.0, "mfa": 1.5,
                "email": 1.8, "outlook": 1.5, "exchange": 1.5,
                "server": 2.0, "backup": 1.5, "active directory": 2.0,
            },
            "urgency_words": ["urgent", "locked out", "cannot login", "critical"],
        },
        "Network": {
            "keywords": {
                "network": 2.0, "wifi": 2.0, "internet": 2.0, "connection": 1.8,
                "vpn": 2.5, "proxy": 1.5, "firewall": 1.8, "router": 2.0,
                "ethernet": 1.5, "lan": 1.5, "wan": 1.5, "dns": 2.0,
                "ip address": 1.8, "subnet": 1.5, "gateway": 1.5,
                "connectivity": 1.8, "disconnect": 1.5, "offline": 1.8,
            },
            "urgency_words": ["no internet", "down", "offline", "cannot connect"],
        },
        "Hardware": {
            "keywords": {
                "laptop": 2.0, "desktop": 2.0, "computer": 1.5, "mouse": 1.2,
                "keyboard": 1.2, "monitor": 1.5, "screen": 1.3, "printer": 1.8,
                "scanner": 1.3, "headset": 1.0, "webcam": 1.2, "cable": 1.0,
                "port": 1.2, "usb": 1.3, "hdmi": 1.0, "charger": 1.5,
                "battery": 1.5, "power": 1.3, "device": 1.0,
            },
            "urgency_words": ["broken", "damaged", "not working", "failed", "smoke", "fire", "burning", "overheating"],
        },
        "Software": {
            "keywords": {
                "software": 2.0, "application": 2.0, "app": 1.5, "program": 1.5,
                "install": 2.0, "uninstall": 1.5, "update": 1.5, "upgrade": 1.5,
                "license": 1.8, "activation": 1.5, "patch": 1.5,
                "crash": 2.0, "error": 1.5, "bug": 1.5, "freeze": 1.5,
                "slow": 1.3, "performance": 1.3, "database": 1.8,
            },
            "urgency_words": ["crash", "not working", "data loss", "corrupted"],
        },
    }
    
    # Severity indicators
    SEVERITY_KEYWORDS = {
        "critical": ["fire", "smoke", "burning", "explosion", "data loss", "security breach", "hack"],
        "high": ["urgent", "asap", "immediately", "critical", "down", "offline", "broken", "failed"],
        "medium": ["soon", "important", "issue", "problem", "not working"],
        "low": ["question", "how to", "help", "information", "request"],
    }
    
    def classify(self, message: str) -> ClassificationResult:
        """
        Classify ticket and determine priority
        
        Args:
            message: Ticket message/description
            
        Returns:
            ClassificationResult with category, severity, priority, etc.
        """
        message_lower = message.lower()
        
        # Score each category
        category_scores = {}
        detected_keywords = []
        
        for category, rules in self.CATEGORY_RULES.items():
            score = 0.0
            keywords_found = []
            
            # Check keywords with weights
            for keyword, weight in rules["keywords"].items():
                if keyword in message_lower:
                    score += weight
                    keywords_found.append(keyword)
                    detected_keywords.append(keyword)
            
            # Boost score for urgency words
            for urgency_word in rules["urgency_words"]:
                if urgency_word in message_lower:
                    score *= 1.3  # 30% boost
                    break
            
            category_scores[category] = {
                "score": score,
                "keywords": keywords_found
            }
        
        # Determine primary category (highest score)
        if not category_scores or max(cs["score"] for cs in category_scores.values()) == 0:
            # No clear category - default to IT
            primary_category = "IT"
            confidence = 0.3
            category_keywords = []
        else:
            primary_category = max(category_scores, key=lambda k: category_scores[k]["score"])
            total_score = sum(cs["score"] for cs in category_scores.values())
            confidence = category_scores[primary_category]["score"] / total_score if total_score > 0 else 0.0
            category_keywords = category_scores[primary_category]["keywords"]
        
        # Determine severity
        severity = self._determine_severity(message_lower)
        
        # Calculate priority score (0-100)
        priority_score = self._calculate_priority(severity, confidence, message_lower)
        
        # Identify subcategories (other categories with significant scores)
        subcategories = [
            cat for cat, data in category_scores.items()
            if cat != primary_category and data["score"] > 1.0
        ]
        
        return ClassificationResult(
            category=primary_category,
            severity=severity,
            priority_score=priority_score,
            confidence=min(confidence, 1.0),
            detected_keywords=category_keywords[:5],  # Top 5 keywords
            subcategories=subcategories
        )
    
    def _determine_severity(self, message_lower: str) -> str:
        """Determine severity level based on keywords"""
        # Check critical keywords first
        for keyword in self.SEVERITY_KEYWORDS["critical"]:
            if keyword in message_lower:
                return "critical"
        
        # Check high severity
        for keyword in self.SEVERITY_KEYWORDS["high"]:
            if keyword in message_lower:
                return "high"
        
        # Check medium severity
        for keyword in self.SEVERITY_KEYWORDS["medium"]:
            if keyword in message_lower:
                return "medium"
        
        # Check low severity
        for keyword in self.SEVERITY_KEYWORDS["low"]:
            if keyword in message_lower:
                return "low"
        
        # Default to medium
        return "medium"
    
    def _calculate_priority(self, severity: str, confidence: float, message_lower: str) -> float:
        """
        Calculate priority score (0-100)
        
        Formula: Base severity score * confidence * urgency multiplier
        """
        # Base severity scores
        severity_scores = {
            "critical": 100,
            "high": 75,
            "medium": 50,
            "low": 25
        }
        
        base_score = severity_scores.get(severity, 50)
        
        # Urgency multiplier
        urgency_words = ["urgent", "asap", "immediately", "critical", "emergency"]
        urgency_multiplier = 1.3 if any(word in message_lower for word in urgency_words) else 1.0
        
        # Calculate final score
        priority = base_score * (0.7 + 0.3 * confidence) * urgency_multiplier
        
        return min(priority, 100.0)  # Cap at 100

