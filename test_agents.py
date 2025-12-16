"""
Quick test script to verify all agents are working.
"""

import asyncio
from backend.models.schemas import Location
from backend.agents.satellite_agent import satellite_agent
from backend.agents.climate_agent import climate_agent
from backend.agents.news_agent import news_agent


async def test_agents():
    """Test all agents with sample Indian farm coordinates."""
    
    # Sample location: Nashik, Maharashtra (known for grapes, onions)
    location = Location(
        latitude=20.0,
        longitude=73.7,
        district="Nashik",
        state="Maharashtra"
    )
    
    print("=" * 60)
    print("🧪 Testing Agro-Sentinel Agents")
    print("=" * 60)
    
    # Test 1: Satellite Agent
    print("\n1️⃣ Testing Satellite Scout...")
    try:
        satellite_data = await satellite_agent.get_ndvi_data(location)
        if satellite_data:
            print(f"   ✅ NDVI: {satellite_data.ndvi:.3f}")
            print(f"   ✅ Anomaly: {satellite_data.anomaly_detected}")
            print(f"   ✅ Message: {satellite_data.message}")
        else:
            print("   ⚠️ No satellite data available (may need valid API key)")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Climate Agent
    print("\n2️⃣ Testing Climate Validator...")
    try:
        weather_data = await climate_agent.get_weather_data(location)
        if weather_data:
            print(f"   ✅ Temperature: {weather_data.temperature}°C")
            print(f"   ✅ Humidity: {weather_data.humidity}%")
            print(f"   ✅ Risk Level: {weather_data.risk_level}")
        else:
            print("   ⚠️ No weather data available")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: News Agent
    print("\n3️⃣ Testing Community Listener...")
    try:
        news_alerts = await news_agent.search_news(location, "grape")
        print(f"   ✅ Found {len(news_alerts)} news alerts")
        if news_alerts:
            print(f"   ✅ Top Alert: {news_alerts[0].title}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Agent Testing Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_agents())
