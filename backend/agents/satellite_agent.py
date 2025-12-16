"""
Agent 1: Satellite Scout
Monitors farm from space using AgroMonitoring API (Sentinel-2 data).
"""

import httpx
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from backend.config import settings
from backend.models.schemas import SatelliteData, Location


class SatelliteAgent:
    """Fetches and analyzes satellite imagery data."""
    
    BASE_URL = "http://api.agromonitoring.com/agro/1.0"
    
    def __init__(self):
        self.api_key = settings.agromonitoring_api_key
    
    async def get_ndvi_data(self, location: Location, days_back: int = 7) -> Optional[SatelliteData]:
        """
        Fetch NDVI (vegetation health) data for a location.
        
        Args:
            location: Farm coordinates
            days_back: Number of days to look back for satellite imagery
            
        Returns:
            SatelliteData object or None if no data available
        """
        try:
            # First, create a polygon ID for the location (simplified square around point)
            polygon_id = await self._create_polygon(location)
            
            if not polygon_id:
                return None
            
            # Get satellite imagery data
            start_date = int((datetime.utcnow() - timedelta(days=days_back)).timestamp())
            end_date = int(datetime.utcnow().timestamp())
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/ndvi/history",
                    params={
                        "polyid": polygon_id,
                        "start": start_date,
                        "end": end_date,
                        "appid": self.api_key
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data and len(data) > 0:
                        latest = data[-1]  # Most recent data
                        ndvi_mean = latest.get("data", {}).get("mean", 0)
                        
                        # Detect anomaly: NDVI < 0.3 indicates unhealthy vegetation
                        anomaly = ndvi_mean < 0.3
                        
                        return SatelliteData(
                            ndvi=ndvi_mean,
                            timestamp=datetime.fromtimestamp(latest.get("dt", end_date)),
                            anomaly_detected=anomaly,
                            message="Biological anomaly detected - vegetation health is critical!" if anomaly else "Vegetation health is normal."
                        )
                
                return None
                
        except Exception as e:
            print(f"Satellite Agent Error: {e}")
            return None
    
    async def _create_polygon(self, location: Location) -> Optional[str]:
        """
        Create a polygon around the farm location.
        Uses a simplified square of ~100m x 100m around the point.
        """
        try:
            # Create a small polygon (approximately 100m square)
            lat, lon = location.latitude, location.longitude
            offset = 0.0009  # Roughly 100 meters
            
            polygon_data = {
                "name": f"Farm_{lat}_{lon}",
                "geo_json": {
                    "type": "Feature",
                    "properties": {},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[
                            [lon - offset, lat - offset],
                            [lon + offset, lat - offset],
                            [lon + offset, lat + offset],
                            [lon - offset, lat + offset],
                            [lon - offset, lat - offset]
                        ]]
                    }
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/polygons",
                    params={"appid": self.api_key},
                    json=polygon_data,
                    timeout=30.0
                )
                
                if response.status_code == 201:
                    result = response.json()
                    return result.get("id")
                
                return None
                
        except Exception as e:
            print(f"Polygon creation error: {e}")
            return None
    
    def analyze_threat(self, satellite_data: SatelliteData) -> Dict[str, Any]:
        """
        Analyze satellite data and determine threat level.
        
        Returns:
            Dictionary with threat assessment
        """
        if satellite_data.anomaly_detected:
            return {
                "agent": "satellite_scout",
                "status": "ALERT",
                "threat_level": "MEDIUM",
                "message": f"NDVI at {satellite_data.ndvi:.2f} - Vegetation stress detected. Initiating Climate Validator check.",
                "recommendations": [
                    "Check for pest infestation",
                    "Inspect crop health manually",
                    "Verify irrigation system"
                ]
            }
        else:
            return {
                "agent": "satellite_scout",
                "status": "NORMAL",
                "threat_level": "LOW",
                "message": f"NDVI at {satellite_data.ndvi:.2f} - Healthy vegetation detected.",
                "recommendations": []
            }


# Singleton instance
satellite_agent = SatelliteAgent()
