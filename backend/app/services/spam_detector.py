"""
Spam Detection Service

Implements intelligent spam detection using multiple heuristics:
- Keyword matching (common spam phrases)
- Capitalization analysis (excessive caps)
- Punctuation analysis (excessive exclamation marks)
- Content length validation
- Pattern matching (URLs, phone numbers in suspicious context)

This is a rule-based system that can be extended with ML models in the future.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
import re
from typing import List, Dict
from ..config import settings


class SpamDetector:
    """Spam detection engine using multiple heuristics"""
    
    # Comprehensive spam keyword list
    SPAM_KEYWORDS: List[str] = [
        'click here', 'buy now', 'limited time', 'act now', 'winner', 'congratulations',
        'free money', 'nigerian prince', 'inheritance', 'lottery', 'casino',
        'viagra', 'pills', 'weight loss', 'make money fast', 'work from home',
        'investment opportunity', 'bitcoin giveaway', 'crypto giveaway', 'double your money',
        'risk free', 'no obligation', 'cancel anytime', 'as seen on',
        'this is not spam', 'click below', 'subscribe now', 'unsubscribe',
        'earn money online', 'get paid', 'free trial', 'limited offer',
        'special promotion', 'best price', 'lowest price', 'call now',
        'order now', 'instant access', 'click here now', 'apply now'
    ]
    
    # Suspicious patterns
    URL_PATTERN = re.compile(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')
    
    def __init__(self):
        self.keyword_threshold = settings.SPAM_KEYWORD_THRESHOLD
        self.caps_ratio_threshold = settings.SPAM_CAPS_RATIO
        self.punctuation_threshold = settings.SPAM_PUNCTUATION_THRESHOLD
    
    def detect(self, message: str) -> Dict[str, any]:
        """
        Detect if message is spam
        
        Returns:
            dict with keys:
                - is_spam: bool
                - confidence: float (0.0 to 1.0)
                - reasons: list of detection reasons
        """
        if not message or len(message.strip()) < 3:
            return {"is_spam": False, "confidence": 0.0, "reasons": []}
        
        msg_lower = message.lower()
        reasons = []
        spam_score = 0.0
        
        # 1. Keyword matching
        keyword_count = sum(1 for kw in self.SPAM_KEYWORDS if kw in msg_lower)
        if keyword_count >= self.keyword_threshold:
            spam_score += 0.4
            reasons.append(f"Contains {keyword_count} spam keywords")
        
        # 2. Excessive capitalization
        if len(message) > 10:
            caps_count = sum(1 for c in message if c.isupper())
            caps_ratio = caps_count / len(message)
            if caps_ratio > self.caps_ratio_threshold:
                spam_score += 0.3
                reasons.append(f"Excessive capitals ({caps_ratio:.1%})")
        
        # 3. Excessive punctuation (exclamation/question marks)
        punct_count = sum(1 for c in message if c in '!?')
        if punct_count > self.punctuation_threshold:
            spam_score += 0.2
            reasons.append(f"Excessive punctuation ({punct_count} marks)")
        
        # 4. Suspicious URLs with spam keywords
        urls = self.URL_PATTERN.findall(message)
        if urls and keyword_count > 0:
            spam_score += 0.3
            reasons.append("Contains suspicious URLs with spam keywords")
        
        # 5. Very short messages with trigger words
        if len(message.strip()) < 10:
            trigger_words = ['buy', 'win', 'free', 'click', 'now']
            if any(word in msg_lower for word in trigger_words):
                spam_score += 0.2
                reasons.append("Short message with trigger words")
        
        # 6. Repeated characters/words (e.g., "BUYYY NOWWW!!!")
        if re.search(r'(.)\1{3,}', message):  # Same char repeated 4+ times
            spam_score += 0.15
            reasons.append("Contains repeated characters")
        
        # Normalize spam score to 0-1 range
        spam_score = min(spam_score, 1.0)
        
        # Determine if spam (threshold: 0.5)
        is_spam = spam_score >= 0.5
        
        return {
            "is_spam": is_spam,
            "confidence": spam_score,
            "reasons": reasons
        }
    
    def is_spam(self, message: str) -> bool:
        """Simple boolean spam check"""
        result = self.detect(message)
        return result["is_spam"]

