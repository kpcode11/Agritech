"""
Agent 3: Community Listener
Scrapes agricultural news for pest/disease outbreaks in the region.
"""

import feedparser
import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Any
from backend.models.schemas import NewsAlert, Location


class NewsAgent:
    """Monitors agricultural news and government advisories."""
    
    # Keywords that indicate pest/disease threats
    THREAT_KEYWORDS = [
        "locust", "armyworm", "fall armyworm", "pest attack",
        "crop loss", "disease outbreak", "fungal attack", "blight",
        "aphid", "whitefly", "bollworm", "stem borer",
        "crop damage", "infestation", "plant disease"
    ]
    
    async def search_news(self, location: Location, crop_type: str = "") -> List[NewsAlert]:
        """
        Search for agricultural news relevant to the location and crop.
        
        Args:
            location: Farm location (uses district/state for search)
            crop_type: Type of crop (optional, for filtering)
            
        Returns:
            List of relevant news alerts
        """
        alerts = []
        
        try:
            # Build search query
            location_terms = []
            if location.district:
                location_terms.append(location.district)
            if location.state:
                location_terms.append(location.state)
            
            location_str = " ".join(location_terms) if location_terms else "India"
            
            # Search multiple RSS feeds
            queries = [
                f"{location_str} agriculture pest",
                f"{location_str} crop disease",
                f"{location_str} farmer alert"
            ]
            
            if crop_type:
                queries.append(f"{location_str} {crop_type} damage")
            
            for query in queries:
                news_items = await self._fetch_google_news_rss(query)
                
                for item in news_items:
                    # Check if article mentions threat keywords
                    matched_keywords = self._extract_threat_keywords(item)
                    
                    if matched_keywords:
                        alerts.append(NewsAlert(
                            title=item.get("title", ""),
                            summary=item.get("summary", ""),
                            source=item.get("source", "Unknown"),
                            published_date=item.get("published_date", datetime.utcnow()),
                            keywords_matched=matched_keywords,
                            relevance_score=len(matched_keywords) / len(self.THREAT_KEYWORDS)
                        ))
            
            # Sort by relevance and recency
            alerts.sort(key=lambda x: (x.relevance_score, x.published_date), reverse=True)
            
            # Return top 5 most relevant
            return alerts[:5]
            
        except Exception as e:
            print(f"News Agent Error: {e}")
            return []
    
    async def _fetch_google_news_rss(self, query: str) -> List[Dict[str, Any]]:
        """Fetch news from Google News RSS feed."""
        try:
            url = f"https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=15.0)
                
                if response.status_code == 200:
                    feed = feedparser.parse(response.text)
                    
                    articles = []
                    for entry in feed.entries[:10]:  # Limit to 10 per query
                        # Parse publication date
                        pub_date = datetime.utcnow()
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            pub_date = datetime(*entry.published_parsed[:6])
                        
                        # Only include recent news (last 30 days)
                        if (datetime.utcnow() - pub_date).days <= 30:
                            articles.append({
                                "title": entry.get("title", ""),
                                "summary": entry.get("summary", ""),
                                "source": entry.get("source", {}).get("title", "Google News"),
                                "published_date": pub_date,
                                "link": entry.get("link", "")
                            })
                    
                    return articles
            
            return []
            
        except Exception as e:
            print(f"RSS fetch error: {e}")
            return []
    
    def _extract_threat_keywords(self, article: Dict[str, Any]) -> List[str]:
        """Extract threat keywords from article text."""
        text = f"{article.get('title', '')} {article.get('summary', '')}".lower()
        
        matched = []
        for keyword in self.THREAT_KEYWORDS:
            if keyword.lower() in text:
                matched.append(keyword)
        
        return matched
    
    def analyze_threat(self, alerts: List[NewsAlert], location: Location) -> Dict[str, Any]:
        """
        Analyze news alerts and determine community threat level.
        
        Args:
            alerts: List of news alerts
            location: Farm location
            
        Returns:
            Dictionary with threat assessment
        """
        if not alerts:
            return {
                "agent": "community_listener",
                "status": "NORMAL",
                "threat_level": "LOW",
                "message": "No pest/disease outbreaks reported in your region.",
                "alerts_found": 0,
                "recommendations": []
            }
        
        # Calculate threat level based on number and relevance of alerts
        high_relevance_alerts = [a for a in alerts if a.relevance_score > 0.3]
        
        if len(high_relevance_alerts) >= 3:
            threat_level = "CRITICAL"
            status = "ALERT"
            message = f"⚠️ {len(high_relevance_alerts)} pest/disease outbreaks reported in {location.district or location.state or 'your region'}!"
        elif len(alerts) >= 2:
            threat_level = "HIGH"
            status = "ALERT"
            message = f"Multiple agricultural alerts ({len(alerts)}) detected in nearby areas."
        else:
            threat_level = "MEDIUM"
            status = "WARNING"
            message = f"Isolated reports of crop issues in {location.state or 'region'}."
        
        # Extract top threats
        top_threats = []
        for alert in alerts[:3]:
            top_threats.append(f"{alert.title} ({', '.join(alert.keywords_matched[:3])})")
        
        return {
            "agent": "community_listener",
            "status": status,
            "threat_level": threat_level,
            "message": message,
            "alerts_found": len(alerts),
            "top_threats": top_threats,
            "recommendations": [
                "Consult local agricultural officer",
                "Join farmer WhatsApp groups for real-time updates",
                "Implement preventive measures immediately"
            ]
        }


# Singleton instance
news_agent = NewsAgent()
