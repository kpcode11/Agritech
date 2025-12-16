"""
Agent 4: Vision Doctor
Uses Google Gemini Vision to diagnose plant diseases from images.
"""

import google.generativeai as genai
from PIL import Image
import io
from typing import Dict, Any, Optional
from backend.config import settings
from backend.models.schemas import DiseaseDetection


class VisionAgent:
    """Analyzes plant images for disease detection."""
    
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    async def analyze_image(self, image_data: bytes, crop_type: str = "") -> Optional[DiseaseDetection]:
        """
        Analyze plant/leaf image for disease detection.
        
        Args:
            image_data: Image bytes
            crop_type: Type of crop (helps improve accuracy)
            
        Returns:
            DiseaseDetection object or None if analysis fails
        """
        try:
            # Open image
            image = Image.open(io.BytesIO(image_data))
            
            # Craft detailed prompt for Indian crops
            prompt = f"""You are an expert agricultural pathologist specializing in Indian crops.

Analyze this image of a {crop_type + ' ' if crop_type else ''}plant/leaf and provide a detailed diagnosis.

**Instructions:**
1. Identify if there's any disease, pest damage, or nutritional deficiency
2. Name the specific disease/pest (use common Indian names if applicable)
3. List visible symptoms
4. Provide treatment recommendations using products available in India
5. Estimate severity: MILD, MODERATE, or SEVERE

**Important:** Focus on common Indian crop diseases like:
- Bacterial Blight
- Fungal Leaf Spot
- Powdery Mildew
- Downy Mildew
- Fruit Borer damage
- Aphid/Whitefly infestation
- Nutrient deficiency (Nitrogen, Iron, Magnesium)

**Response Format (strictly follow this JSON structure):**
{{
    "disease_name": "Name of disease/pest",
    "confidence": 0.95,
    "affected_crop": "Crop name if identifiable",
    "symptoms": ["Symptom 1", "Symptom 2", "Symptom 3"],
    "recommended_treatment": "Detailed treatment recommendation with specific product names available in India",
    "severity": "MILD/MODERATE/SEVERE"
}}

If the image is unclear or shows a healthy plant, respond with:
{{
    "disease_name": "Healthy Plant",
    "confidence": 0.9,
    "affected_crop": "Crop name",
    "symptoms": ["No visible symptoms"],
    "recommended_treatment": "No treatment needed. Continue regular care.",
    "severity": "MILD"
}}
"""
            
            # Generate response
            response = self.model.generate_content([prompt, image])
            
            # Parse response (expecting JSON-like structure)
            result_text = response.text.strip()
            
            # Try to extract JSON from response
            import json
            
            # Remove markdown code blocks if present
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            try:
                result_data = json.loads(result_text)
                
                return DiseaseDetection(
                    disease_name=result_data.get("disease_name", "Unknown"),
                    confidence=result_data.get("confidence", 0.7),
                    affected_crop=result_data.get("affected_crop", crop_type),
                    symptoms=result_data.get("symptoms", []),
                    recommended_treatment=result_data.get("recommended_treatment", "Consult agricultural expert"),
                    severity=result_data.get("severity", "MODERATE")
                )
            except json.JSONDecodeError:
                # Fallback: Parse text response manually
                return self._parse_text_response(result_text, crop_type)
                
        except Exception as e:
            print(f"Vision Agent Error: {e}")
            return None
    
    def _parse_text_response(self, text: str, crop_type: str) -> DiseaseDetection:
        """Fallback parser for non-JSON responses."""
        # Simple heuristic parsing
        lines = text.lower().split('\n')
        
        disease_name = "Unidentified Issue"
        symptoms = []
        treatment = "Please consult a local agricultural expert for proper diagnosis."
        severity = "MODERATE"
        
        for line in lines:
            if "disease" in line or "pest" in line:
                disease_name = line.strip()
                break
        
        if "severe" in text.lower():
            severity = "SEVERE"
        elif "mild" in text.lower():
            severity = "MILD"
        
        return DiseaseDetection(
            disease_name=disease_name,
            confidence=0.6,
            affected_crop=crop_type,
            symptoms=symptoms if symptoms else ["Analysis incomplete"],
            recommended_treatment=treatment,
            severity=severity
        )
    
    def analyze_threat(self, detection: DiseaseDetection) -> Dict[str, Any]:
        """
        Convert disease detection into threat assessment format.
        
        Args:
            detection: Disease detection result
            
        Returns:
            Dictionary with threat assessment
        """
        if detection.disease_name.lower() == "healthy plant":
            return {
                "agent": "vision_doctor",
                "status": "HEALTHY",
                "threat_level": "LOW",
                "message": "✅ Plant appears healthy. No disease detected.",
                "diagnosis": None,
                "recommendations": ["Continue regular monitoring", "Maintain current care routine"]
            }
        
        # Map severity to threat level
        severity_map = {
            "MILD": "MEDIUM",
            "MODERATE": "HIGH",
            "SEVERE": "CRITICAL"
        }
        
        threat_level = severity_map.get(detection.severity, "HIGH")
        
        return {
            "agent": "vision_doctor",
            "status": "DISEASE_DETECTED",
            "threat_level": threat_level,
            "message": f"🔬 Disease Identified: {detection.disease_name} (Confidence: {detection.confidence*100:.0f}%)",
            "diagnosis": {
                "disease": detection.disease_name,
                "confidence": detection.confidence,
                "severity": detection.severity,
                "symptoms": detection.symptoms
            },
            "recommendations": [
                detection.recommended_treatment,
                "Isolate affected plants if possible",
                "Document progression with photos"
            ]
        }


# Singleton instance
vision_agent = VisionAgent()
