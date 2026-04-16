"""
AI Farming Assistant - Backend API
Handles AI analysis for location and field recommendations
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
import httpx
import json

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize LLM with API key
API_KEY = os.getenv("OPENAI_API_KEY", "sk-UT94f2FtJXokhYZJAFbnkA")
BASE_URL = "https://genailab.tcs.in"

# Initialize custom HTTP client with SSL verification disabled
http_client = httpx.Client(verify=False)

try:
    llm = ChatOpenAI(
        base_url=BASE_URL,
        model="azure_ai/genailab-maas-DeepSeek-V3-0324",
        api_key=API_KEY,
        http_client=http_client
    )
    print("✅ AI Model initialized successfully")
except Exception as e:
    print(f"⚠️ Warning: Could not initialize AI model: {str(e)}")
    llm = None

# ===== ENDPOINTS =====

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'AI Farming Assistant Backend Running',
        'ai_model': 'DeepSeek-V3' if llm else 'Not Available'
    }), 200


@app.route('/api/analyze-location', methods=['POST'])
def analyze_location():
    """
    Analyze a farming location and provide recommendations
    Expected input:
    {
        "location": "Punjab, India",
        "latitude": 31.5204,
        "longitude": 74.3587,
        "current_crops": ["wheat", "rice"],
        "farm_size": 25,
        "soil_type": "loamy"
    }
    """
    try:
        data = request.get_json()
        location = data.get('location', 'Unknown')
        latitude = data.get('latitude', '')
        longitude = data.get('longitude', '')
        current_crops = data.get('current_crops', [])
        farm_size = data.get('farm_size', 0)
        soil_type = data.get('soil_type', 'unknown')

        if not llm:
            return jsonify({
                'status': 'error',
                'message': 'AI model not available. Please check API configuration.'
            }), 503

        # Create prompt for location analysis
        prompt = f"""
        You are an expert agricultural consultant. Analyze this farming location and provide recommendations:
        
        Location: {location}
        Farm Size: {farm_size} acres
        Soil Type: {soil_type}
        
        IMPORTANT: Provide your response EXACTLY in this JSON format with all 6 required fields:
        {{
            "1": "Suitability score (1-100) for farming in this location",
            "2": "Top 3 recommended crops for this region (as a numbered list)",
            "3": "Key challenges to address for farming here",
            "4": "Best planting season for this region",
            "5": "Water requirements estimation (annual for the farm size)",
            "6": "Soil improvement suggestions specific to {soil_type} soil"
        }}
        
        Be specific and actionable in your recommendations.
        """

        # Get AI response
        response = llm.invoke(prompt)
        analysis = response.content

        # Try to parse as JSON, otherwise return as text
        try:
            json_response = json.loads(analysis)
            is_json = True
        except:
            json_response = {'analysis': analysis}
            is_json = False

        return jsonify({
            'status': 'success',
            'location': location,
            'analysis': json_response,
            'is_json': is_json
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Analysis failed: {str(e)}'
        }), 500


@app.route('/api/analyze-field', methods=['POST'])
def analyze_field():
    """
    Analyze a specific field and provide insights
    Expected input:
    {
        "field_name": "North Field",
        "coordinates": {"lat": 31.5204, "lng": 74.3587},
        "crop": "corn",
        "growth_stage": "Week 5-6",
        "current_conditions": {
            "soil_moisture": 40,
            "temperature": 28,
            "soil_ph": 6.5
        }
    }
    """
    try:
        data = request.get_json()
        field_name = data.get('field_name', 'Field')
        crop = data.get('crop', 'Unknown')
        growth_stage = data.get('growth_stage', 'Unknown')
        conditions = data.get('current_conditions', {})

        if not llm:
            return jsonify({
                'status': 'error',
                'message': 'AI model not available. Please check API configuration.'
            }), 503

        # Create prompt for field analysis
        prompt = f"""
        Analyze this agricultural field and provide recommendations:
        
        Field: {field_name}
        Crop: {crop}
        Growth Stage: {growth_stage}
        
        Current Conditions:
        - Soil Moisture: {conditions.get('soil_moisture', 'N/A')}%
        - Temperature: {conditions.get('temperature', 'N/A')}°C
        - Soil pH: {conditions.get('soil_ph', 'N/A')}
        
        Please provide:
        1. Overall field health score (1-100)
        2. Water requirements for next 7 days
        3. Fertilizer recommendations
        4. Potential disease risks
        5. Harvest readiness estimate (if applicable)
        6. Immediate actions needed
        
        Format your response as JSON.
        """

        # Get AI response
        response = llm.invoke(prompt)
        analysis = response.content

        # Try to parse as JSON
        try:
            json_response = json.loads(analysis)
            is_json = True
        except:
            json_response = {'analysis': analysis}
            is_json = False

        return jsonify({
            'status': 'success',
            'field': field_name,
            'crop': crop,
            'analysis': json_response,
            'is_json': is_json
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Field analysis failed: {str(e)}'
        }), 500


@app.route('/api/crop-recommendation', methods=['POST'])
def crop_recommendation():
    """
    Get crop recommendations based on location and conditions
    Expected input:
    {
        "location": "Punjab, India",
        "season": "kharif",
        "soil_type": "loamy",
        "water_availability": "high",
        "farm_size": 25
    }
    """
    try:
        data = request.get_json()
        location = data.get('location', 'Unknown')
        season = data.get('season', 'Any')
        soil_type = data.get('soil_type', 'Unknown')
        water_availability = data.get('water_availability', 'Medium')
        farm_size = data.get('farm_size', 0)

        if not llm:
            return jsonify({
                'status': 'error',
                'message': 'AI model not available. Please check API configuration.'
            }), 503

        # Create prompt for recommendations
        prompt = f"""
        Recommend the best crops for this farming scenario:
        
        Location: {location}
        Season: {season}
        Soil Type: {soil_type}
        Water Availability: {water_availability}
        Farm Size: {farm_size} acres
        
        Provide:
        1. Top 5 recommended crops with profitability ratings
        2. Expected yield per crop
        3. Market demand for each crop
        4. Water requirements comparison
        5. Risk assessment for each crop
        6. Suggested crop rotation strategy
        
        Format as JSON with clear structure.
        """

        # Get AI response
        response = llm.invoke(prompt)
        recommendations = response.content

        # Try to parse as JSON
        try:
            json_response = json.loads(recommendations)
            is_json = True
        except:
            json_response = {'recommendations': recommendations}
            is_json = False

        return jsonify({
            'status': 'success',
            'location': location,
            'season': season,
            'recommendations': json_response,
            'is_json': is_json
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Recommendation failed: {str(e)}'
        }), 500


@app.route('/api/irrigation-plan', methods=['POST'])
def irrigation_plan():
    """
    Generate detailed irrigation plan
    Expected input:
    {
        "crop": "corn",
        "soil_type": "loamy",
        "water_source": "well",
        "climate": "semi-arid",
        "farm_size": 25
    }
    """
    try:
        data = request.get_json()
        crop = data.get('crop', 'Unknown')
        soil_type = data.get('soil_type', 'Unknown')
        water_source = data.get('water_source', 'Unknown')
        climate = data.get('climate', 'Temperate')
        farm_size = data.get('farm_size', 0)

        if not llm:
            return jsonify({
                'status': 'error',
                'message': 'AI model not available. Please check API configuration.'
            }), 503

        # Create prompt for irrigation planning
        prompt = f"""
        Create a detailed irrigation plan for farming:
        
        Crop: {crop}
        Soil Type: {soil_type}
        Water Source: {water_source}
        Climate: {climate}
        Farm Size: {farm_size} acres
        
        Provide:
        1. Irrigation schedule (days between watering)
        2. Water quantity per irrigation (liters/acre)
        3. Best irrigation method
        4. Seasonal water requirements (in liters)
        5. Cost-benefit analysis
        6. Water conservation tips
        7. Weather-based adjustments
        
        Format as JSON with clear, actionable information.
        """

        # Get AI response
        response = llm.invoke(prompt)
        plan = response.content

        # Try to parse as JSON
        try:
            json_response = json.loads(plan)
            is_json = True
        except:
            json_response = {'plan': plan}
            is_json = False

        return jsonify({
            'status': 'success',
            'crop': crop,
            'plan': json_response,
            'is_json': is_json
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Plan generation failed: {str(e)}'
        }), 500


# ===== ERROR HANDLERS =====

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    print("🌾 AI Farming Assistant Backend Starting...")
    print(f"📡 Base URL: {BASE_URL}")
    print(f"🔑 API Key configured: {API_KEY[:10]}...")
    print("\nAvailable Endpoints:")
    print("  GET  /health                      - Health check")
    print("  POST /api/analyze-location        - Analyze farming location")
    print("  POST /api/analyze-field           - Analyze specific field")
    print("  POST /api/crop-recommendation     - Get crop recommendations")
    print("  POST /api/irrigation-plan         - Generate irrigation plan")
    print("\n🚀 Server running on http://localhost:5000")
    app.run(debug=True, port=5000)
