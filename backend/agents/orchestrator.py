"""
LangGraph Orchestrator
Coordinates all agents to perform threat assessment.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from backend.models.schemas import Location, ThreatAssessment
from backend.agents.satellite_agent import satellite_agent
from backend.agents.climate_agent import climate_agent
from backend.agents.news_agent import news_agent
from backend.agents.vision_agent import vision_agent


class AgentOrchestrator:
    """Orchestrates multi-agent threat assessment workflow."""
    
    async def run_full_assessment(
        self,
        location: Location,
        crop_type: str = "",
        image_data: Optional[bytes] = None
    ) -> ThreatAssessment:
        """
        Run complete threat assessment using all agents.
        
        Workflow:
        1. Satellite Scout checks vegetation health
        2. If anomaly detected -> Climate Validator checks weather
        3. News Agent searches for regional threats
        4. Vision Doctor analyzes image (if provided)
        5. Combine results into final threat assessment
        
        Args:
            location: Farm coordinates
            crop_type: Type of crop
            image_data: Optional image for disease detection
            
        Returns:
            Complete threat assessment
        """
        print("🚀 Starting Multi-Agent Threat Assessment...")
        
        # Initialize result containers
        all_threats = []
        all_recommendations = []
        max_threat_level = "LOW"
        
        # STEP 1: Satellite Scout
        print("📡 Agent 1: Satellite Scout scanning...")
        satellite_data = await satellite_agent.get_ndvi_data(location)
        satellite_result = None
        satellite_anomaly = False
        
        if satellite_data:
            satellite_result = satellite_agent.analyze_threat(satellite_data)
            satellite_anomaly = satellite_data.anomaly_detected
            
            if satellite_result["threat_level"] != "LOW":
                all_threats.append(satellite_result["message"])
                all_recommendations.extend(satellite_result["recommendations"])
                max_threat_level = self._escalate_threat(max_threat_level, satellite_result["threat_level"])
            
            print(f"   └─ Status: {satellite_result['status']} | NDVI: {satellite_data.ndvi:.2f}")
        else:
            print("   └─ No satellite data available")
        
        # STEP 2: Climate Validator (triggered by satellite anomaly or always run)
        print("🌡️ Agent 2: Climate Validator analyzing...")
        weather_data = await climate_agent.get_weather_data(location)
        climate_result = None
        
        if weather_data:
            climate_result = climate_agent.analyze_threat(weather_data, satellite_anomaly)
            
            if climate_result["threats"]:
                all_threats.extend(climate_result["threats"])
                all_recommendations.extend(climate_result["recommendations"])
                max_threat_level = self._escalate_threat(max_threat_level, climate_result["threat_level"])
            
            print(f"   └─ Risk Level: {weather_data.risk_level} | Temp: {weather_data.temperature}°C | Humidity: {weather_data.humidity}%")
        else:
            print("   └─ No weather data available")
        
        # STEP 3: Community Listener
        print("📰 Agent 3: Community Listener searching news...")
        news_alerts = await news_agent.search_news(location, crop_type)
        news_result = news_agent.analyze_threat(news_alerts, location)
        
        if news_result["alerts_found"] > 0:
            all_threats.append(news_result["message"])
            all_recommendations.extend(news_result["recommendations"])
            max_threat_level = self._escalate_threat(max_threat_level, news_result["threat_level"])
            
            print(f"   └─ Found {news_result['alerts_found']} relevant alerts")
        else:
            print("   └─ No regional threats detected")
        
        # STEP 4: Vision Doctor (if image provided)
        vision_result = None
        disease_detection = None
        
        if image_data:
            print("🔬 Agent 4: Vision Doctor analyzing image...")
            disease_detection = await vision_agent.analyze_image(image_data, crop_type)
            
            if disease_detection:
                vision_result = vision_agent.analyze_threat(disease_detection)
                
                if vision_result["status"] != "HEALTHY":
                    all_threats.append(vision_result["message"])
                    all_recommendations.extend(vision_result["recommendations"])
                    max_threat_level = self._escalate_threat(max_threat_level, vision_result["threat_level"])
                
                print(f"   └─ Diagnosis: {disease_detection.disease_name} ({disease_detection.confidence*100:.0f}% confidence)")
            else:
                print("   └─ Image analysis failed")
        
        # FINAL: Combine all assessments
        print(f"\n✅ Assessment Complete | Final Threat Level: {max_threat_level}")
        
        # Calculate confidence based on data sources
        confidence = self._calculate_confidence(
            has_satellite=satellite_data is not None,
            has_weather=weather_data is not None,
            has_news=len(news_alerts) > 0,
            has_vision=disease_detection is not None,
            threat_level=max_threat_level
        )
        
        # Generate detailed analysis
        detailed_analysis = self._generate_detailed_analysis(
            satellite_data, weather_data, news_alerts, disease_detection, max_threat_level
        )
        
        # Add generic recommendations if none found
        if not all_recommendations:
            all_recommendations = self._get_default_recommendations(max_threat_level)
        
        return ThreatAssessment(
            threat_level=max_threat_level,
            confidence=confidence,
            threats_detected=all_threats,
            satellite_status=satellite_data,
            weather_status=weather_data,
            news_alerts=news_alerts,
            disease_detected=disease_detection,
            recommendations=list(set(all_recommendations)),  # Remove duplicates
            detailed_analysis=detailed_analysis,
            timestamp=datetime.utcnow()
        )
    
    def _escalate_threat(self, current: str, new: str) -> str:
        """Return the higher threat level."""
        hierarchy = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
        return current if hierarchy.get(current, 0) >= hierarchy.get(new, 0) else new
    
    def _calculate_confidence(self, has_satellite: bool, has_weather: bool, 
                             has_news: bool, has_vision: bool, threat_level: str) -> float:
        """
        Calculate overall confidence based on data availability and agreement.
        More data sources = higher confidence
        """
        # Base confidence from data sources
        sources_available = sum([has_satellite, has_weather, has_news, has_vision])
        base_confidence = sources_available / 4.0
        
        # Boost confidence if multiple sources agree on high threat
        if threat_level in ["HIGH", "CRITICAL"]:
            if sources_available >= 3:
                base_confidence = min(base_confidence + 0.15, 1.0)
            elif sources_available >= 2:
                base_confidence = min(base_confidence + 0.10, 1.0)
        
        # Reduce confidence if only one source available
        if sources_available == 1:
            base_confidence = max(base_confidence - 0.15, 0.3)
        
        return round(base_confidence, 2)
    
    def _generate_detailed_analysis(self, satellite_data, weather_data, 
                                   news_alerts, disease_detection, threat_level: str) -> str:
        """Generate human-readable analysis summary."""
        parts = []
        
        if satellite_data:
            parts.append(f"🛰️ Satellite Analysis: NDVI index is {satellite_data.ndvi:.2f}. " + 
                        ("Vegetation stress detected - possible pest/disease activity." if satellite_data.anomaly_detected 
                         else "Vegetation appears healthy."))
        
        if weather_data:
            parts.append(f"☁️ Weather Analysis: Current conditions - {weather_data.temperature}°C, " +
                        f"{weather_data.humidity}% humidity. Risk level: {weather_data.risk_level}.")
        
        if news_alerts and len(news_alerts) > 0:
            parts.append(f"📰 Regional Intelligence: {len(news_alerts)} pest/disease reports found in your area.")
        
        if disease_detection:
            parts.append(f"👁️ Vision Analysis: {disease_detection.disease_name} detected with " +
                        f"{disease_detection.confidence*100:.0f}% confidence.")
        
        if threat_level in ["HIGH", "CRITICAL"]:
            parts.append("⚠️ IMMEDIATE ACTION RECOMMENDED - Multiple threat indicators detected.")
        elif threat_level == "MEDIUM":
            parts.append("⚡ MONITOR CLOSELY - Some risk factors present.")
        else:
            parts.append("✅ NO IMMEDIATE THREATS - Continue regular monitoring.")
        
        return " ".join(parts)
    
    def _get_default_recommendations(self, threat_level: str) -> List[str]:
        """Provide default recommendations based on threat level."""
        base_recommendations = [
            "Inspect crops daily for visible symptoms (yellowing, spots, wilting)",
            "Maintain field hygiene - remove dead plant material",
            "Monitor weather conditions regularly"
        ]
        
        if threat_level == "CRITICAL":
            return [
                "🚨 URGENT: Contact agricultural extension officer immediately",
                "Apply approved pesticide/fungicide within 24-48 hours",
                "Increase field inspection to twice daily",
                "Document symptoms with photos for expert consultation",
                "Inform neighboring farmers about potential outbreak"
            ] + base_recommendations
        
        elif threat_level == "HIGH":
            return [
                "⚠️ Apply preventive spray within 48-72 hours",
                "Increase irrigation monitoring - avoid waterlogging",
                "Check field daily for pest presence",
                "Prepare treatment supplies (pesticides, equipment)",
                "Consider isolating affected areas if symptoms appear"
            ] + base_recommendations
        
        elif threat_level == "MEDIUM":
            return [
                "Monitor crops closely for next 5-7 days",
                "Apply organic pest deterrents (neem oil, bio-pesticides)",
                "Ensure proper field drainage",
                "Schedule field visit by agricultural expert if conditions worsen"
            ] + base_recommendations
        
        else:  # LOW
            return [
                "Continue regular crop monitoring schedule",
                "Maintain optimal irrigation practices",
                "Keep pest control supplies ready as precaution"
            ]


# Singleton instance
orchestrator = AgentOrchestrator()
