"""
Agent 2: Climate Validator
Checks environmental suitability for pests using Open-Meteo API.
"""

import httpx
from datetime import datetime
from typing import Dict, Any, Optional
from backend.models.schemas import WeatherData, Location


class ClimateAgent:
    """Analyzes weather patterns and environmental conditions."""
    
    BASE_URL = "https://api.open-meteo.com/v1/forecast"
    
    async def get_weather_data(self, location: Location) -> Optional[WeatherData]:
        """
        Fetch current weather and soil conditions.
        
        Args:
            location: Farm coordinates
            
        Returns:
            WeatherData object or None if unavailable
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.BASE_URL,
                    params={
                        "latitude": location.latitude,
                        "longitude": location.longitude,
                        "current": "temperature_2m,relative_humidity_2m,precipitation",
                        "hourly": "soil_moisture_0_to_1cm",
                        "timezone": "auto"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    current = data.get("current", {})
                    hourly = data.get("hourly", {})
                    
                    # Get current soil moisture (latest value)
                    soil_moisture_values = hourly.get("soil_moisture_0_to_1cm", [])
                    soil_moisture = soil_moisture_values[-1] if soil_moisture_values else 0.0
                    
                    weather = WeatherData(
                        temperature=current.get("temperature_2m", 0),
                        humidity=current.get("relative_humidity_2m", 0),
                        soil_moisture=soil_moisture,
                        precipitation=current.get("precipitation", 0),
                        timestamp=datetime.utcnow()
                    )
                    
                    # Calculate risk level
                    weather.risk_level = self._calculate_risk_level(weather)
                    
                    return weather
                
                return None
                
        except Exception as e:
            print(f"Climate Agent Error: {e}")
            return None
    
    def _calculate_risk_level(self, weather: WeatherData) -> str:
        """
        Calculate pest/disease risk based on environmental conditions.
        
        High Risk Conditions:
        - Humidity > 85% AND Temperature > 24°C -> Fungal diseases
        - High soil moisture + warm temp -> Root rot, bacterial diseases
        """
        risk_score = 0
        
        # High humidity increases fungal disease risk
        if weather.humidity > 85:
            risk_score += 2
        elif weather.humidity > 70:
            risk_score += 1
        
        # Warm temperatures favor pest activity
        if weather.temperature > 28:
            risk_score += 2
        elif weather.temperature > 24:
            risk_score += 1
        
        # High soil moisture can cause root diseases
        if weather.soil_moisture > 0.4:
            risk_score += 1
        
        # Map score to risk level
        if risk_score >= 4:
            return "CRITICAL"
        elif risk_score >= 3:
            return "HIGH"
        elif risk_score >= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def analyze_threat(self, weather: WeatherData, satellite_anomaly: bool = False) -> Dict[str, Any]:
        """
        Analyze weather data and correlate with satellite findings.
        
        Args:
            weather: Current weather data
            satellite_anomaly: Whether satellite detected an anomaly
            
        Returns:
            Dictionary with threat assessment
        """
        threats = []
        recommendations = []
        
        # Fungal disease risk
        if weather.humidity > 85 and weather.temperature > 24:
            threats.append("High risk of fungal diseases (Blight, Mildew)")
            recommendations.append("Apply preventive fungicide (Mancozeb) within 48 hours")
            recommendations.append("Improve field drainage")
        
        # Pest incubation conditions
        if weather.temperature > 28 and weather.humidity > 70:
            threats.append("Favorable conditions for pest breeding")
            recommendations.append("Monitor for caterpillar/aphid activity")
            recommendations.append("Consider prophylactic neem spray")
        
        # Root disease risk
        if weather.soil_moisture > 0.4 and weather.temperature > 25:
            threats.append("Risk of root rot and bacterial wilt")
            recommendations.append("Reduce irrigation frequency")
            recommendations.append("Check for waterlogging")
        
        # If satellite detected anomaly + bad weather = escalate
        if satellite_anomaly and weather.risk_level in ["HIGH", "CRITICAL"]:
            threat_level = "CRITICAL"
            message = "⚠️ CRITICAL: Vegetation stress + pest-favorable climate detected!"
        elif satellite_anomaly or weather.risk_level in ["HIGH", "CRITICAL"]:
            threat_level = "HIGH"
            message = f"Weather conditions ({weather.risk_level} risk) may be affecting crops."
        else:
            threat_level = weather.risk_level
            message = "Climate conditions are within normal range."
        
        return {
            "agent": "climate_validator",
            "status": "ALERT" if threat_level in ["HIGH", "CRITICAL"] else "NORMAL",
            "threat_level": threat_level,
            "message": message,
            "threats": threats,
            "recommendations": recommendations,
            "conditions": {
                "temperature": f"{weather.temperature}°C",
                "humidity": f"{weather.humidity}%",
                "soil_moisture": f"{weather.soil_moisture:.2f}"
            }
        }


# Singleton instance
climate_agent = ClimateAgent()
