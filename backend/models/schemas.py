from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class Location(BaseModel):
    """Farm location coordinates."""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    district: Optional[str] = None
    state: Optional[str] = None


class SatelliteData(BaseModel):
    """Satellite imagery analysis result."""
    ndvi: float = Field(..., description="Normalized Difference Vegetation Index")
    ndmi: Optional[float] = Field(None, description="Normalized Difference Moisture Index")
    timestamp: datetime
    anomaly_detected: bool = False
    message: Optional[str] = None


class WeatherData(BaseModel):
    """Weather and climate data."""
    temperature: float
    humidity: float
    soil_moisture: float
    precipitation: Optional[float] = None
    timestamp: datetime
    risk_level: str = "LOW"  # LOW, MEDIUM, HIGH, CRITICAL


class NewsAlert(BaseModel):
    """Agricultural news and alerts."""
    title: str
    summary: Optional[str] = None
    source: str
    published_date: datetime
    keywords_matched: List[str]
    relevance_score: float


class DiseaseDetection(BaseModel):
    """Disease detection from image analysis."""
    disease_name: str
    confidence: float
    affected_crop: Optional[str] = None
    symptoms: List[str]
    recommended_treatment: str
    severity: str = "MODERATE"  # MILD, MODERATE, SEVERE


class ThreatAssessment(BaseModel):
    """Overall threat assessment from all agents."""
    threat_level: str = "LOW"  # LOW, MEDIUM, HIGH, CRITICAL
    confidence: float = Field(0.0, ge=0.0, le=1.0, description="Overall confidence score (0-1)")
    threats_detected: List[str] = []
    satellite_status: Optional[SatelliteData] = None
    weather_status: Optional[WeatherData] = None
    news_alerts: List[NewsAlert] = []
    disease_detected: Optional[DiseaseDetection] = None
    recommendations: List[str] = []
    detailed_analysis: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class FarmProfile(BaseModel):
    """Farm profile stored in database."""
    farm_id: str
    farmer_name: str
    location: Location
    crop_type: str
    area_hectares: float
    phone_number: Optional[str] = None
    language_preference: str = "en"  # en, hi, mr
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_scan: Optional[datetime] = None
