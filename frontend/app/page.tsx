'use client';

import { useState } from 'react';

interface RiskAssessment {
  threat_level: string;
  confidence: number;
  threats_detected: string[];
  recommendations: string[];
  detailed_analysis?: string;
  satellite_status?: any;
  weather_status?: any;
  news_alerts?: any[];
}

export default function Home() {
  const [location, setLocation] = useState({ lat: 19.0760, lng: 72.8777 });
  const [district, setDistrict] = useState('Mumbai');
  const [cropType, setCropType] = useState('general');
  const [assessment, setAssessment] = useState<RiskAssessment | null>(null);
  const [loading, setLoading] = useState(false);

  const assessRisk = async () => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/assess?latitude=${location.lat}&longitude=${location.lng}&district=${district}&crop_type=${cropType}`, {
        method: 'POST',
      });
      const data = await response.json();
      setAssessment(data);
    } catch (error) {
      console.error('Assessment failed:', error);
      alert('Failed to assess risk. Make sure the backend is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'CRITICAL': return 'bg-red-600';
      case 'HIGH': return 'bg-orange-500';
      case 'MEDIUM': return 'bg-yellow-500';
      case 'LOW': return 'bg-green-500';
      default: return 'bg-gray-500';
    }
  };

  return (
    <div className="min-h-screen bg-linear-to-br from-green-50 to-blue-50">
      {/* Header */}
      <header className="bg-white shadow-md">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-4xl font-bold text-green-700">🌾 Agro-Sentinel</h1>
          <p className="text-gray-600 mt-2">AI-Powered Multi-Agent Crop Protection System</p>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Control Panel */}
          <div className="lg:col-span-1 bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-2xl font-semibold mb-4 text-gray-800">📍 Farm Location</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Latitude</label>
                <input
                  type="number"
                  value={location.lat}
                  onChange={(e) => setLocation({ ...location, lat: parseFloat(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 text-gray-900"
                  step="0.0001"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Longitude</label>
                <input
                  type="number"
                  value={location.lng}
                  onChange={(e) => setLocation({ ...location, lng: parseFloat(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 text-gray-900"
                  step="0.0001"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">District</label>
                <input
                  type="text"
                  value={district}
                  onChange={(e) => setDistrict(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 text-gray-900"
                  placeholder="e.g., Mumbai, Nashik"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Crop Type</label>
                <select
                  value={cropType}
                  onChange={(e) => setCropType(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 text-gray-900"
                >
                  <option value="general">General</option>
                  <option value="rice">Rice</option>
                  <option value="wheat">Wheat</option>
                  <option value="cotton">Cotton</option>
                  <option value="sugarcane">Sugarcane</option>
                  <option value="tomato">Tomato</option>
                  <option value="potato">Potato</option>
                  <option value="grape">Grape</option>
                </select>
              </div>

              <button
                onClick={assessRisk}
                disabled={loading}
                className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                {loading ? '⏳ Analyzing...' : '🔍 Assess Risk'}
              </button>
            </div>
          </div>

          {/* Results Panel */}
          <div className="lg:col-span-2 space-y-6">
            {/* Info Card */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h2 className="text-2xl font-semibold mb-4 text-gray-800">ℹ️ About the System</h2>
              <div className="space-y-3 text-gray-700">
                <p className="flex items-start">
                  <span className="mr-2">🛰️</span>
                  <span><strong>Satellite Scout:</strong> Monitors vegetation health using NDVI data</span>
                </p>
                <p className="flex items-start">
                  <span className="mr-2">☁️</span>
                  <span><strong>Weather Validator:</strong> Analyzes climate conditions for pest risk</span>
                </p>
                <p className="flex items-start">
                  <span className="mr-2">📰</span>
                  <span><strong>News Listener:</strong> Tracks regional pest outbreak reports</span>
                </p>
                <p className="flex items-start">
                  <span className="mr-2">👁️</span>
                  <span><strong>Vision Doctor:</strong> Diagnoses diseases from leaf images</span>
                </p>
              </div>
            </div>

            {/* Risk Assessment Results */}
            {assessment && (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <h2 className="text-2xl font-semibold mb-4 text-gray-800">📊 Risk Assessment Results</h2>
                
                {/* Risk Level Badge */}
                <div className="mb-6">
                  <div className={`inline-block ${getRiskColor(assessment.threat_level)} text-white px-6 py-3 rounded-lg text-xl font-bold`}>
                    {assessment.threat_level} RISK
                  </div>
                  <div className="mt-3">
                    <div className="flex items-center gap-2">
                      <span className="text-gray-600 font-medium">Confidence Score:</span>
                      <div className="flex-1 max-w-xs bg-gray-200 rounded-full h-3">
                        <div 
                          className="bg-blue-600 h-3 rounded-full transition-all duration-500"
                          style={{ width: `${assessment.confidence * 100}%` }}
                        />
                      </div>
                      <span className="text-gray-800 font-bold">{(assessment.confidence * 100).toFixed(0)}%</span>
                    </div>
                  </div>
                </div>

                {/* Detailed Analysis */}
                {assessment.detailed_analysis && (
                  <div className="mb-6 bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                    <h3 className="text-lg font-semibold mb-2 text-blue-900">📋 Analysis Summary</h3>
                    <p className="text-blue-800">{assessment.detailed_analysis}</p>
                  </div>
                )}

                {/* Threats */}
                {assessment.threats_detected && assessment.threats_detected.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold mb-3 text-gray-800">⚠️ Detected Threats</h3>
                    <div className="space-y-2">
                      {assessment.threats_detected.map((threat, idx) => (
                        <div key={idx} className="bg-red-50 border-l-4 border-red-500 p-3 rounded">
                          <p className="font-medium text-red-800">{threat}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Data Sources Status */}
                <div className="mb-6">
                  <h3 className="text-lg font-semibold mb-3 text-gray-800">📡 Data Sources</h3>
                  <div className="grid grid-cols-2 gap-3">
                    <div className={`p-3 rounded ${assessment.satellite_status ? 'bg-green-50 border-green-500' : 'bg-gray-100 border-gray-300'} border-l-4`}>
                      <span className="font-medium">🛰️ Satellite:</span>
                      <span className="ml-2">{assessment.satellite_status ? '✓ Active' : '○ No Data'}</span>
                    </div>
                    <div className={`p-3 rounded ${assessment.weather_status ? 'bg-green-50 border-green-500' : 'bg-gray-100 border-gray-300'} border-l-4`}>
                      <span className="font-medium">☁️ Weather:</span>
                      <span className="ml-2">{assessment.weather_status ? '✓ Active' : '○ No Data'}</span>
                    </div>
                    <div className={`p-3 rounded ${assessment.news_alerts && assessment.news_alerts.length > 0 ? 'bg-green-50 border-green-500' : 'bg-gray-100 border-gray-300'} border-l-4`}>
                      <span className="font-medium">📰 News:</span>
                      <span className="ml-2">{assessment.news_alerts && assessment.news_alerts.length > 0 ? `✓ ${assessment.news_alerts.length} Alerts` : '○ No Alerts'}</span>
                    </div>
                    <div className={`p-3 rounded bg-gray-100 border-gray-300 border-l-4`}>
                      <span className="font-medium">👁️ Vision:</span>
                      <span className="ml-2">○ No Image</span>
                    </div>
                  </div>
                </div>

                {/* Recommendations */}
                {assessment.recommendations && assessment.recommendations.length > 0 && (
                  <div>
                    <h3 className="text-lg font-semibold mb-3 text-gray-800">💡 Recommendations</h3>
                    <ul className="space-y-2">
                      {assessment.recommendations.map((rec, idx) => (
                        <li key={idx} className="flex items-start bg-green-50 p-3 rounded">
                          <span className="text-green-600 mr-2 text-xl shrink-0">✓</span>
                          <span className="text-gray-700">{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* No Recommendations Warning */}
                {(!assessment.recommendations || assessment.recommendations.length === 0) && (
                  <div className="bg-yellow-50 border-l-4 border-yellow-500 p-4 rounded">
                    <p className="text-yellow-800">⚠️ No specific recommendations available. Continue regular monitoring.</p>
                  </div>
                )}
              </div>
            )}

            {/* Instructions */}
            {!assessment && !loading && (
              <div className="bg-blue-50 border-l-4 border-blue-500 p-6 rounded-lg">
                <h3 className="font-semibold text-blue-900 mb-2">🚀 Getting Started</h3>
                <ol className="list-decimal list-inside space-y-2 text-blue-800">
                  <li>Enter your farm coordinates (or use the defaults for Mumbai)</li>
                  <li>Specify your district and crop type</li>
                  <li>Click "Assess Risk" to run the multi-agent analysis</li>
                  <li>The system will check satellite data, weather, and news</li>
                </ol>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white mt-12 py-6 border-t">
        <div className="container mx-auto px-4 text-center text-gray-600">
          <p className="font-semibold">🌾 Agro-Sentinel - Built with ❤️ for Indian Farmers</p>
          <p className="text-sm mt-2">Multi-Agent AI System | Real-time Monitoring | Proactive Protection</p>
        </div>
      </footer>
    </div>
  );
}
