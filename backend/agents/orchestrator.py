"""
LangGraph Orchestrator
Coordinates all agents to perform threat assessment.
"""

from typing import Dict, Any, Optional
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
        
        return ThreatAssessment(
            threat_level=max_threat_level,
            threats_detected=all_threats,
            satellite_status=satellite_data,
            weather_status=weather_data,
            news_alerts=news_alerts,
            disease_detected=disease_detection,
            recommendations=list(set(all_recommendations)),  # Remove duplicates
            timestamp=datetime.utcnow()
        )
    
    def _escalate_threat(self, current: str, new: str) -> str:
        """Return the higher threat level."""
        hierarchy = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
        return current if hierarchy.get(current, 0) >= hierarchy.get(new, 0) else new


# Singleton instance
orchestrator = AgentOrchestrator()
