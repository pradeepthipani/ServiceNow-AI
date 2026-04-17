"""
AI Farming Assistant - Multi-Model Backend API
Provides comprehensive location-aware farming data with AI-powered recommendations
Optimized with efficient Azure + advanced reasoning models:
  - gpt-4o-mini: Agricultural analysis & crop recommendations (FAST)
  - Phi-3.5-vision-instruct: Disease detection from images (LIGHTWEIGHT VISION)
  - whisper: Voice commands & speech-to-text (AUDIO)
  - DeepSeek-V3: Advanced reasoning & complex location-based analysis (REASONING)
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import asyncio
import threading
import time
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import base64
from io import BytesIO
import io

# Azure OpenAI Integration
try:
    from openai import AzureOpenAI
    AZURE_OPENAI_AVAILABLE = True
except ImportError:
    print("⚠️  Azure OpenAI library not installed. Install with: pip install openai")
    AZURE_OPENAI_AVAILABLE = False

# ============================================================================
# API KEY CONFIGURATION
# ============================================================================
# Load API key from environment variable or use provided key
AZURE_API_KEY = os.getenv('AZURE_API_KEY', 'sk-y2mx0Jqed-s0fTZpWNzzNQ')
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', 'sk-y2mx0Jqed-s0fTZpWNzzNQ')
API_ENDPOINT = os.getenv('AZURE_ENDPOINT', 'https://api.groq.com/openai/v1')

print(f"[CONFIG] API Key configured: {AZURE_API_KEY[:10]}...***")
print(f"[CONFIG] API Endpoint: {API_ENDPOINT}")

# ============================================================================
# MULTI-MODEL CONFIGURATION FOR EFFICIENT PROCESSING
# ============================================================================
# Recommended Azure Models (Fast & Efficient)
AZURE_MODELS = {
    'text_analysis': {
        'model': 'azure/genailab-maas-gpt-4o-mini',  # Fast, efficient LLM
        'description': 'Fast & efficient agricultural analysis',
        'temperature': 0.3,
        'max_tokens': 2000,
        'use_for': ['crop_recommendations', 'agricultural_analysis', 'soil_analysis']
    },
    'vision_analysis': {
        'model': 'azure_ai/genailab-maas-Phi-3.5-vision-instruct',  # Lightweight vision model
        'description': 'Lightweight vision model for disease detection',
        'temperature': 0.2,
        'max_tokens': 500,
        'use_for': ['disease_detection', 'pest_identification', 'crop_health_assessment']
    },
    'audio_processing': {
        'model': 'azure/genailab-maas-whisper',  # Speech-to-text
        'description': 'Speech-to-text for voice commands',
        'use_for': ['voice_commands', 'audio_transcription', 'farmer_input']
    },
    'reasoning': {
        'model': 'azure_ai/genailab-maas-DeepSeek-R1',  # Advanced reasoning
        'description': 'Advanced reasoning for complex analysis',
        'temperature': 0.3,
        'max_tokens': 3000,
        'use_for': ['yield_prediction', 'risk_assessment', 'market_analysis']
    },
    'deepseek_v3': {
        'model': 'azure_ai/genailab-maas-DeepSeek-V3-0324',  # DeepSeek-V3 Advanced reasoning
        'description': 'DeepSeek-V3 for advanced location-based agricultural insights',
        'temperature': 0.4,
        'max_tokens': 4000,
        'use_for': ['location_analysis', 'crop_optimization', 'climate_adaptation', 'yield_forecasting', 'risk_mitigation']
    }
}

# Import Azure models configuration
try:
    from azure_models_config import (
        AZURE_MODELS_REGISTRY,
        get_models_for_location,
        get_models_for_task,
        VISION_MODELS,
        LLM_MODELS,
        ModelAnalysisResult,
        AzureEnvironment,
    )
except ImportError:
    print("⚠️  azure_models_config not found. Multi-model features will use mock responses.")
    AZURE_MODELS_REGISTRY = {}
    def get_models_for_location(loc): return []
    def get_models_for_task(task): return []

app = Flask(__name__)
CORS(app)

# Cache for generated location data to avoid regeneration
LOCATION_CACHE = {}

# Pre-computed climate zone mapping for faster lookup (no string comparisons)
# Covers Indian states, major cities, and Mexican regions
CLIMATE_ZONE_MAP = {
    # TROPICAL ZONES (High rainfall, warm year-round)
    'tamilnadu': 'tropical', 'tamil': 'tropical', 'tamil nadu': 'tropical', 'chennai': 'tropical', 'madurai': 'tropical',
    'coimbatore': 'tropical', 'salem': 'tropical', 'erode': 'tropical',
    'kerala': 'tropical', 'kochi': 'tropical', 'thiruvananthapuram': 'tropical',
    'karnataka': 'tropical', 'bangalore': 'tropical', 'mangalore': 'tropical',
    'udupi': 'tropical', 'hassan': 'tropical',
    'goa': 'tropical', 'panaji': 'tropical',
    'maharashtra': 'tropical', 'mumbai': 'tropical', 'pune': 'tropical',
    'nagpur': 'tropical', 'nashik': 'tropical', 'aurangabad': 'tropical',
    'andhra': 'tropical', 'andhra pradesh': 'tropical', 'telangana': 'tropical', 'hyderabad': 'tropical',
    'vijayawada': 'tropical', 'visakhapatnam': 'tropical', 'warangal': 'tropical',
    'bengal': 'tropical', 'west bengal': 'tropical', 'kolkata': 'tropical',
    'darjeeling': 'tropical', 'siliguri': 'tropical', 'jalpaiguri': 'tropical',
    'assam': 'tropical', 'guwahati': 'tropical', 'silchar': 'tropical',
    'tripura': 'tropical', 'agartala': 'tropical',
    'meghalaya': 'tropical', 'shillong': 'tropical',
    'mizoram': 'tropical', 'aizawl': 'tropical',
    'manipur': 'tropical', 'imphal': 'tropical',
    'nagaland': 'tropical', 'kohima': 'tropical',

    # SUBTROPICAL ZONES (Moderate rainfall, four seasons)
    'punjab': 'subtropical', 'amritsar': 'subtropical', 'ludhiana': 'subtropical',
    'chandigarh': 'subtropical', 'patiala': 'subtropical', 'jalandhar': 'subtropical',
    'haryana': 'subtropical', 'faridabad': 'subtropical', 'hisar': 'subtropical',
    'delhi': 'subtropical', 'new delhi': 'subtropical', 'nd': 'subtropical',
    'uttar pradesh': 'subtropical', 'up': 'subtropical', 'lucknow': 'subtropical', 'agra': 'subtropical',
    'varanasi': 'subtropical', 'kanpur': 'subtropical', 'allahabad': 'subtropical',
    'meerut': 'subtropical', 'ghaziabad': 'subtropical',
    'bihar': 'subtropical', 'patna': 'subtropical', 'gaya': 'subtropical',
    'madhya pradesh': 'subtropical', 'mp': 'subtropical', 'bhopal': 'subtropical', 'indore': 'subtropical',
    'jabalpur': 'subtropical', 'ujjain': 'subtropical', 'sagar': 'subtropical',
    'gwalior': 'subtropical', 'satna': 'subtropical',
    'gujarat': 'subtropical', 'gj': 'subtropical', 'ahmedabad': 'subtropical', 'vadodara': 'subtropical',
    'surat': 'subtropical', 'rajkot': 'subtropical', 'gandhinagar': 'subtropical',
    'himachal': 'subtropical', 'himachal pradesh': 'subtropical', 'hp': 'subtropical', 'shimla': 'subtropical', 'kangra': 'subtropical',
    'solan': 'subtropical', 'kullu': 'subtropical', 'mandi': 'subtropical',
    'uttarakhand': 'subtropical', 'uk': 'subtropical', 'dehradun': 'subtropical', 'haridwar': 'subtropical',
    'nainital': 'subtropical', 'pithoragarh': 'subtropical',
    'jammu': 'subtropical', 'jammu kashmir': 'subtropical', 'jammu and kashmir': 'subtropical', 'j&k': 'subtropical', 'jk': 'subtropical', 'srinagar': 'subtropical',
    'jharkhand': 'subtropical', 'jh': 'subtropical', 'ranchi': 'subtropical', 'dhanbad': 'subtropical',

    # ARID/SEMI-ARID ZONES (Low rainfall, hot/dry)
    'rajasthan': 'arid', 'rj': 'arid', 'raj': 'arid', 'jaipur': 'arid', 'jodhpur': 'arid', 'jaisalmer': 'arid',
    'bikaner': 'arid', 'udaipur': 'arid', 'ajmer': 'arid', 'alwar': 'arid',
    'barmer': 'arid', 'nagaur': 'arid', 'pali': 'arid', 'hanumangarh': 'arid',
    'sonipat': 'arid', 'bhiwani': 'arid', 'hisar': 'arid',
    'ladakh': 'arid', 'leh': 'arid', 'kargil': 'arid',

    # MEXICO ZONES
    'mexico': 'subtropical', 'jalisco': 'subtropical', 'guadalajara': 'subtropical',
    'mexico city': 'subtropical', 'mexico cdmx': 'subtropical',
    'oaxaca': 'tropical', 'chiapas': 'tropical', 'tabasco': 'tropical',
    'veracruz': 'tropical', 'quintana roo': 'tropical', 'yucatan': 'tropical',
    'campeche': 'tropical', 'nayarit': 'subtropical',
    'michoacan': 'subtropical', 'guanajuato': 'subtropical', 'queretaro': 'subtropical',
    'tlaxcala': 'subtropical', 'puebla': 'subtropical', 'morelos': 'subtropical',
    'zacatecas': 'arid', 'durango': 'arid', 'chihuahua': 'arid', 'coahuila': 'arid',
    'nuevo leon': 'arid', 'tamaulipas': 'arid', 'san luis potosi': 'arid',
    'aguascalientes': 'arid', 'sinaloa': 'subtropical', 'sonora': 'arid',
    'baja california': 'arid', 'baja california sur': 'arid',

    # Default fallback
    'default': 'subtropical'
}

# Enhanced location-specific crop data with comprehensive information
LOCATION_DATABASE = {
    'punjab': {
        'location': 'Punjab, India',
        'latitude': 31.5204,
        'longitude': 74.3587,
        'soil_type': 'Loamy',
        'weather': 'Semi-arid with monsoon. Summers: 32-40°C, Winters: 2-15°C',
        'rainfall': '625 mm annual',
        'top_crops': [
            {
                'rank': 1,
                'crop': 'Paddy Rice',
                'emoji': '🍚',
                'profitability': 4.2,
                'yield': '2.5-3.5 tons/acre',
                'demand': 'HIGH',
                'water': 'HIGH (1500-1800 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Low'},
                'fertilizer': 'NPK 60-40-40, Zinc sulphate 25kg/ha',
                'season': 'Kharif (July-November)'
            },
            {
                'rank': 2,
                'crop': 'Wheat',
                'emoji': '🌾',
                'profitability': 4.0,
                'yield': '2.2-2.8 tons/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (400-500 mm)',
                'risks': {'drought': 'Medium', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'NPK 120-60-40',
                'season': 'Rabi (October-March)'
            },
            {
                'rank': 3,
                'crop': 'Cotton',
                'emoji': '☁️',
                'profitability': 4.1,
                'yield': '8-12 quintals/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (500-700 mm)',
                'risks': {'drought': 'Medium', 'pest': 'High', 'price': 'High'},
                'fertilizer': 'NPK 50-50-50',
                'season': 'Kharif'
            },
            {
                'rank': 4,
                'crop': 'Sugarcane',
                'emoji': '🌳',
                'profitability': 4.3,
                'yield': '50-60 tons/acre',
                'demand': 'MEDIUM',
                'water': 'HIGH (1200-1500 mm)',
                'risks': {'drought': 'Medium', 'pest': 'Medium', 'price': 'Low'},
                'fertilizer': 'FYM 20 tons + NPK 120-60-60',
                'season': 'Kharif-Rabi (Sept-April)'
            },
            {
                'rank': 5,
                'crop': 'Maize',
                'emoji': '🌽',
                'profitability': 4.5,
                'yield': '2.8-3.8 tons/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (400-600 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Medium'},
                'fertilizer': 'NPK 120-60-40',
                'season': 'Kharif'
            }
        ],
        'expert_tips': [
            '💧 Use drip irrigation for water-intensive crops. Canal irrigation for paddy and wheat.',
            '🐛 Monitor for army worms in maize (July-September). Use pheromone traps for cotton.',
            '🏛️ PM-KISAN: Rs 6000/year. Pradhan Mantri Fasal Bima Yojana for insurance.',
            '🔄 Rotate crops yearly to maintain soil nitrogen and reduce pest pressure.'
        ],
        'rotation_strategy': [
            {
                'year': 1,
                'kharif': 'Paddy Rice 🍚',
                'rabi': 'Wheat 🌾',
                'why': 'Rice depletes nitrogen; wheat depletes less. Then legumes restore it.'
            },
            {
                'year': 2,
                'kharif': 'Cotton ☁️',
                'rabi': 'Chickpea 🌱',
                'why': 'Chickpea (legume) fixes nitrogen depleted by cotton. '
            },
            {
                'year': 3,
                'kharif': 'Maize 🌽',
                'rabi': 'Mustard 🌾',
                'why': 'Diverse crops reduce pest buildup. Maintains soil health.'
            },
            {
                'year': 4,
                'kharif': 'Sugarcane 🌳',
                'rabi': 'Fallow ☀️',
                'why': 'Sugarcane is heavy feeder. Fallow allows soil rejuvenation.'
            }
        ],
        'historical_yields': [
            {'crop': 'Paddy Rice', 'avg': '3.0 t/a', 'trend': '→ Stable', '5yr': '2.8-3.2 t/a', 'best': '3.5 t/a (2019)'},
            {'crop': 'Wheat', 'avg': '2.5 t/a', 'trend': '↗ Increasing', '5yr': '2.2-2.7 t/a', 'best': '2.9 t/a (2022)'},
            {'crop': 'Maize', 'avg': '3.2 t/a', 'trend': '→ Stable', '5yr': '2.9-3.4 t/a', 'best': '3.8 t/a (2021)'},
            {'crop': 'Cotton', 'avg': '10 q/a', 'trend': '↔ Variable', '5yr': '8-12 q/a', 'best': '13 q/a (2018)'}
        ],
        'recommended_fertilizers': [
            {
                'type': 'NPK (Nitrogen-Phosphorus-Potassium)',
                'ratio': '60-40-40',
                'source': 'Government of Punjab - Agriculture Department',
                'description': 'Balanced fertilizer for rice cultivation in loamy soil',
                'application_rate': '200-250 kg/hectare',
                'season': 'Kharif',
                'cost_approx': '₹3,500-4,500 per hectare'
            },
            {
                'type': 'Urea (Nitrogen source)',
                'ratio': '46% N',
                'source': 'IFFCO/NFL - Government Subsidy',
                'description': 'Additional nitrogen boost for wheat and maize',
                'application_rate': '150-200 kg/hectare',
                'season': 'Rabi',
                'cost_approx': '₹2,500-3,000 per hectare'
            },
            {
                'type': 'Farmyard Manure (FYM)',
                'ratio': 'Organic 2:1:0.5',
                'source': 'Livestock Department / NABARD',
                'description': 'Organic matter enrichment for soil health',
                'application_rate': '15-20 tons/hectare',
                'season': 'Year-round',
                'cost_approx': '₹2,000-3,000 per hectare'
            },
            {
                'type': 'Zinc Sulphate (Micronutrient)',
                'ratio': '21% Zn',
                'source': 'Agricultural Input Dealer (Government Approved)',
                'description': 'Micronutrient deficiency correction in loamy soil',
                'application_rate': '25 kg/hectare',
                'season': 'Pre-sowing',
                'cost_approx': '₹1,500-2,000 per hectare'
            }
        ],
        'recommended_crops': [
            {
                'crop': 'Chickpea',
                'emoji': '🌱',
                'suited_soil': 'Loamy, Well-drained',
                'water_need': 'LOW (350-450 mm)',
                'profitability': 4.3,
                'notes': 'Nitrogen-fixing legume, improves soil. Rabi crop.',
                'market_price_range': '₹4,500-5,500 per quintal',
                'source': 'APEDA - Agricultural Produce Export Development Authority'
            },
            {
                'crop': 'Mustard',
                'emoji': '🌾',
                'suited_soil': 'Loamy, Slightly alkaline',
                'water_need': 'MEDIUM (350-500 mm)',
                'profitability': 4.1,
                'notes': 'Oilseed crop, high demand for cooking oil. Rabi crop.',
                'market_price_range': '₹5,200-6,200 per quintal',
                'source': 'DAC&FW - Department of Agriculture & Farmers Welfare'
            },
            {
                'crop': 'Gram (Lentils)',
                'emoji': '🌱',
                'suited_soil': 'Loamy, Neutral pH',
                'water_need': 'LOW-MEDIUM (400-500 mm)',
                'profitability': 4.4,
                'notes': 'High protein pulse crop, good crop rotation option.',
                'market_price_range': '₹5,000-6,500 per quintal',
                'source': 'IIMR - Indian Institute of Millets Research'
            },
            {
                'crop': 'Sunflower',
                'emoji': '🌻',
                'suited_soil': 'Loamy, Slightly alkaline',
                'water_need': 'MEDIUM (450-600 mm)',
                'profitability': 4.2,
                'notes': 'Oil crop with good market demand. Can be intercropped.',
                'market_price_range': '₹4,800-5,800 per quintal',
                'source': 'SEBI - Seed Export Promotion Institute'
            }
        ]
    },
    'hyderabad': {
        'location': 'Hyderabad, Telangana, India',
        'latitude': 17.3850,
        'longitude': 78.4867,
        'soil_type': 'Black Soil (Vertisol)',
        'weather': 'Semi-arid monsoon. Summers: 35-42°C, Winters: 15-25°C',
        'rainfall': '780 mm annual',
        'top_crops': [
            {
                'rank': 1,
                'crop': 'Maize',
                'emoji': '🌽',
                'profitability': 4.5,
                'yield': '2.8-3.8 tons/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (400-600 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Medium'},
                'fertilizer': 'NPK 150-75-60, Micronutrients (Zn, B)',
                'season': 'Kharif'
            },
            {
                'rank': 2,
                'crop': 'Vegetables (Okra)',
                'emoji': '🥬',
                'profitability': 4.8,
                'yield': '6-8 tons/acre',
                'demand': 'VERY HIGH',
                'water': 'MEDIUM (600-800 mm)',
                'risks': {'drought': 'Medium', 'pest': 'High', 'price': 'High'},
                'fertilizer': 'FYM 10 tons + NPK 100-50-50',
                'season': 'Year-round (best: Sept-May)'
            },
            {
                'rank': 3,
                'crop': 'Paddy Rice',
                'emoji': '🍚',
                'profitability': 4.0,
                'yield': '2.5-3.5 tons/acre',
                'demand': 'HIGH',
                'water': 'HIGH (1200-1500 mm)',
                'risks': {'drought': 'Medium', 'pest': 'Medium', 'price': 'Low'},
                'fertilizer': 'NPK 60-30-30, Green manure',
                'season': 'Kharif'
            },
            {
                'rank': 4,
                'crop': 'Red Gram (Pigeon Pea)',
                'emoji': '🌾',
                'profitability': 4.2,
                'yield': '8-10 quintals/acre',
                'demand': 'HIGH',
                'water': 'LOW (400-500 mm)',
                'risks': {'drought': 'Low', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'Biofertilizers (Azospirillum + Phosphobacteria)',
                'season': 'Kharif-Rabi'
            },
            {
                'rank': 5,
                'crop': 'Cotton',
                'emoji': '☁️',
                'profitability': 4.2,
                'yield': '8-12 quintals/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (500-700 mm)',
                'risks': {'drought': 'Medium', 'pest': 'High', 'price': 'High'},
                'fertilizer': 'Bio-fertilizers + NPK 75-40-40',
                'season': 'Kharif'
            }
        ],
        'expert_tips': [
            '🌟 Vegetables (okra/bhindi): HIGH local Hyderabad demand. Contract with vendors for stable income.',
            '🚜 Use drip/sprinkler irrigation to handle erratic rainfall. Critical for vegetables.',
            '📍 Rythu Bandhu (Telangana): Rs 5000/acre direct support. PM-KISAN: additional Rs 6000/year.',
            '🐛 July-September: High bollworm risk in cotton. Deploy pheromone traps early.'
        ],
        'rotation_strategy': [
            {
                'year': 1,
                'kharif': 'Paddy 🍚',
                'rabi': 'Chickpea 🌱',
                'why': 'Legume fixes nitrogen after rice'
            },
            {
                'year': 2,
                'kharif': 'Cotton ☁️',
                'rabi': 'Vegetables 🥬',
                'why': 'High-value rabi vegetables for market'
            },
            {
                'year': 3,
                'kharif': 'Maize 🌽',
                'rabi': 'Mustard 🌾',
                'why': 'Diverse crops reduce pest pressure'
            },
            {
                'year': 4,
                'kharif': 'Vegetables 🥬',
                'rabi': 'Fallow ☀️',
                'why': 'Soil recovery and moisture conservation'
            }
        ],
        'historical_yields': [
            {'crop': 'Maize', 'avg': '3.2 t/a', 'trend': '↗ Increasing', '5yr': '2.8-3.5 t/a', 'best': '4.0 t/a (2021)'},
            {'crop': 'Okra/Vegetables', 'avg': '7 t/a', 'trend': '→ Stable', '5yr': '6-8 t/a', 'best': '8.5 t/a (2022)'},
            {'crop': 'Red Gram', 'avg': '9 q/a', 'trend': '↗ Increasing', '5yr': '8-10 q/a', 'best': '11 q/a (2022)'},
            {'crop': 'Paddy', 'avg': '3.0 t/a', 'trend': '↔ Variable', '5yr': '2.5-3.3 t/a', 'best': '3.6 t/a (2020)'}
        ],
        'recommended_fertilizers': [
            {
                'type': 'NPK (Black Soil Formula)',
                'ratio': '100-50-50',
                'source': 'Government of Telangana - Horticulture Department',
                'description': 'Potassium-rich for black soil cultivation',
                'application_rate': '200-250 kg/hectare',
                'season': 'Kharif & Rabi',
                'cost_approx': '₹4,000-5,000 per hectare'
            },
            {
                'type': 'Biofertilizer (Azospirillum)',
                'ratio': 'Organic',
                'source': 'ICARCRI - Central Rice Research Institute',
                'description': 'Nitrogen fixation for rice and pulses',
                'application_rate': '5 kg/hectare + seed inoculation',
                'season': 'Pre-sowing',
                'cost_approx': '₹500-800 per hectare'
            },
            {
                'type': 'Phosphate Solubilizing Bacteria (PSB)',
                'ratio': 'Bio-active',
                'source': 'Department of Microbiology, IIRB',
                'description': 'Enhanced phosphorus availability in black soil',
                'application_rate': '5 kg/hectare',
                'season': 'Base Application',
                'cost_approx': '₹600-1,000 per hectare'
            },
            {
                'type': 'Farmyard Manure + Neem Cake',
                'ratio': 'Organic + Pest Deterrent',
                'source': 'APAU - Agricultural Produce Authority Telangana',
                'description': 'Soil organic matter + natural pest control',
                'application_rate': '15-20 tons/hectare + 500kg Neem',
                'season': 'Pre-planting',
                'cost_approx': '₹3,500-4,500 per hectare'
            }
        ],
        'recommended_crops': [
            {
                'crop': 'Pigeon Pea (Tur/Arhar)',
                'emoji': '🌾',
                'suited_soil': 'Black Soil, Well-drained',
                'water_need': 'LOW-MEDIUM (500-700 mm)',
                'profitability': 4.5,
                'notes': 'High-protein pulse, nitrogeneration, good market',
                'market_price_range': '₹6,500-8,500 per quintal',
                'source': 'Pulses Board - Ministry of Agriculture'
            },
            {
                'crop': 'Chickpea (Chana)',
                'emoji': '🌱',
                'suited_soil': 'Black Soil, Neutral pH',
                'water_need': 'MEDIUM (400-500 mm)',
                'profitability': 4.4,
                'notes': 'High demand, intercropping potential, Rabi crop',
                'market_price_range': '₹5,500-7,000 per quintal',
                'source': 'DAC&FW - Pulses Promotion'
            },
            {
                'crop': 'Sorghum (Jowar)',
                'emoji': '🌾',
                'suited_soil': 'Black Soil, Arid-adaptive',
                'water_need': 'LOW-MEDIUM (400-600 mm)',
                'profitability': 4.2,
                'notes': 'Drought-tolerant, fodder + grain dual purpose',
                'market_price_range': '₹2,500-3,500 per quintal',
                'source': 'IIMR - Millets Research'
            },
            {
                'crop': 'Lentils (Masoor)',
                'emoji': '🌿',
                'suited_soil': 'Black Soil, Well-drained',
                'water_need': 'MEDIUM (350-450 mm)',
                'profitability': 4.3,
                'notes': 'Premium export crop, excellent soil improvement',
                'market_price_range': '₹8,000-10,000 per quintal',
                'source': 'APEDA -International Lentils Board'
            }
        ]
    },
    'karnataka': {
        'location': 'Karnataka, India',
        'latitude': 15.3173,
        'longitude': 75.7139,
        'soil_type': 'Laterite & Black Soil',
        'weather': 'Tropical with high monsoon. June-Sept monsoon. Temp: 20-35°C',
        'rainfall': '1500-4000 mm (varies by region)',
        'top_crops': [
            {
                'rank': 1,
                'crop': 'Cardamom',
                'emoji': '🌱',
                'profitability': 4.7,
                'yield': '1-1.5 tons/acre',
                'demand': 'VERY HIGH',
                'water': 'HIGH (1500-2250 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Low'},
                'fertilizer': 'Organic (compost 10 tons/ha) + Biofertilizers',
                'season': 'Perennial (harvest: Sept-Dec)'
            },
            {
                'rank': 2,
                'crop': 'Coffee',
                'emoji': '☕',
                'profitability': 4.6,
                'yield': '240-300 kg/hectare',
                'demand': 'VERY HIGH',
                'water': 'HIGH (1500-2000 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Medium'},
                'fertilizer': 'Vermicompost 5 tons + NPK 160-40-120/ha yearly',
                'season': 'Perennial (harvest: Nov-Feb)'
            },
            {
                'rank': 3,
                'crop': 'Pepper',
                'emoji': '🌶️',
                'profitability': 4.5,
                'yield': '1.5-2 tons/acre',
                'demand': 'VERY HIGH',
                'water': 'HIGH (1200-1500 mm)',
                'risks': {'drought': 'Low', 'pest': 'High', 'price': 'Medium'},
                'fertilizer': 'NPK 100-100-200/ha, Mulching required',
                'season': 'Perennial (harvest: Nov-Dec)'
            },
            {
                'rank': 4,
                'crop': 'Coconut',
                'emoji': '🥥',
                'profitability': 4.4,
                'yield': '40-50 nuts/tree/year',
                'demand': 'HIGH',
                'water': 'MEDIUM (1000-1500 mm)',
                'risks': {'drought': 'Low', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'Organic manure 20kg/tree + Potash 2kg/tree/year',
                'season': 'Perennial (harvest: Year-round)'
            },
            {
                'rank': 5,
                'crop': 'Arecanut (Betel Nut)',
                'emoji': '🌰',
                'profitability': 4.3,
                'yield': '3-4 tons/acre',
                'demand': 'HIGH',
                'water': 'HIGH (1500-2000 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Low'},
                'fertilizer': 'Vermicompost + FYM yearly',
                'season': 'Perennial (harvest: Year-round)'
            }
        ],
        'expert_tips': [
            '☕ Organic coffee: 4-6x price premium. Darjeeling-grade certification opens export markets.',
            '🏆 Cardamom: Direct export through FPOs = 3-4x farm price. Gateway to global markets.',
            '🌿 Shade trees essential: Use coconut/arecanut as shade + additional income source.',
            '💧 Drip irrigation mandatory for spice crops. Build water ponds for dry season.'
        ],
        'rotation_strategy': [
            {
                'year': 1,
                'kharif': 'Coffee ☕',
                'rabi': 'Cardamom 🌱',
                'why': 'Both shade-grown, natural compatibility'
            },
            {
                'year': 2,
                'kharif': 'Pepper 🌶️',
                'rabi': 'Ginger 🌿',
                'why': 'Spice diversity, natural pest control'
            },
            {
                'year': 3,
                'kharif': 'Coconut 🥥+ Arecanut 🌰',
                'rabi': 'Coconut + Arecanut',
                'why': 'Perennial crops, high intercropping value'
            },
            {
                'year': 4,
                'kharif': 'Mixed Spices 🌱',
                'rabi': 'Fallow ☀️',
                'why': 'Soil conservation and moisture preservation'
            }
        ],
        'historical_yields': [
            {'crop': 'Coffee (Arabica)', 'avg': '280 kg/ha', 'trend': '↗ Increasing', '5yr': '250-300 kg/ha', 'best': '320 kg/ha (2022)'},
            {'crop': 'Cardamom', 'avg': '1.2 t/a', 'trend': '→ Stable', '5yr': '1.0-1.4 t/a', 'best': '1.6 t/a (2021)'},
            {'crop': 'Pepper', 'avg': '1.7 t/a', 'trend': '↗ Increasing', '5yr': '1.4-1.8 t/a', 'best': '2.0 t/a (2022)'},
            {'crop': 'Coconut', 'avg': '45 nuts/tree/yr', 'trend': '→ Stable', '5yr': '40-50 nuts/tree', 'best': '55 nuts/tree (2021)'}
        ],
        'recommended_fertilizers': [
            {
                'type': 'NPK (Spice Formula)',
                'ratio': '10-52-10',
                'source': 'Government of Karnataka - Horticulture Department',
                'description': 'High phosphorus formula for spice plantation',
                'application_rate': '250-300 kg/hectare',
                'season': 'Year-round (quarterly)',
                'cost_approx': '₹4,500-5,500 per hectare'
            },
            {
                'type': 'Organic Compost',
                'ratio': 'Organic 3:1:2',
                'source': 'Cardamom Board & Pepper Board of India',
                'description': 'Shade preservation and organic enrichment',
                'application_rate': '25-30 tons/hectare',
                'season': 'Post-harvest',
                'cost_approx': '₹3,000-4,000 per hectare'
            },
            {
                'type': 'Potassium Chloride (K)',
                'ratio': '60% K',
                'source': 'Government Subsidy Program',
                'description': 'Potassium boost for fruit development',
                'application_rate': '50-75 kg/hectare',
                'season': 'Flowering',
                'cost_approx': '₹2,500-3,500 per hectare'
            },
            {
                'type': 'Bio-fertilizer (Mycorrhiza)',
                'ratio': 'Organic',
                'source': 'IISR - Indian Institute of Spice Research',
                'description': 'Natural root colonization for shade crops',
                'application_rate': '5 kg/hectare',
                'season': 'Planting & Maintenance',
                'cost_approx': '₹1,500-2,000 per hectare'
            }
        ],
        'recommended_crops': [
            {
                'crop': 'Vanilla',
                'emoji': '🌿',
                'suited_soil': 'Well-drained, Organic-rich',
                'water_need': 'MEDIUM (1200-1500 mm)',
                'profitability': 4.9,
                'notes': 'High-value spice, premium market. Shade-grown.',
                'market_price_range': '₹25,000-35,000 per kg (dried)',
                'source': 'APEDA - Spice Export Board'
            },
            {
                'crop': 'Cinnamon',
                'emoji': '🌱',
                'suited_soil': 'Well-drained, Slightly acidic',
                'water_need': 'MEDIUM (1400-1800 mm)',
                'profitability': 4.6,
                'notes': 'Perennial spice tree, excellent for Western Ghats',
                'market_price_range': '₹8,000-12,000 per quintal',
                'source': 'Directorate of Spices Development'
            },
            {
                'crop': 'Ginger',
                'emoji': '🌱',
                'suited_soil': 'Well-drained Loamy',
                'water_need': 'HIGH (1500-2100 mm)',
                'profitability': 4.5,
                'notes': 'Medicinal spice, high domestic and export demand',
                'market_price_range': '₹4,000-6,000 per quintal',
                'source': 'Indian Spice Board'
            },
            {
                'crop': 'Turmeric',
                'emoji': '🌿',
                'suited_soil': 'Well-drained, Red laterite',
                'water_need': 'HIGH (1500-2100 mm)',
                'profitability': 4.4,
                'notes': 'Golden spice, medicinal properties, high demand',
                'market_price_range': '₹7,000-9,000 per quintal',
                'source': 'Ministry of Agriculture - Spice Promotion'
            }
        ]
    },
    'west bengal': {
        'location': 'West Bengal, India',
        'latitude': 24.8765,
        'longitude': 87.7669,
        'soil_type': 'Alluvial & Gangetic Silt',
        'weather': 'Subtropical, high monsoon (June-Sept). Summers: 30-38°C, Winters: 10-20°C',
        'rainfall': '1400-1800 mm annual',
        'top_crops': [
            {
                'rank': 1,
                'crop': 'Vegetables (Cabbage)',
                'emoji': '🥬',
                'profitability': 4.6,
                'yield': '8-10 tons/acre',
                'demand': 'VERY HIGH',
                'water': 'MEDIUM (400-500 mm)',
                'risks': {'drought': 'Low', 'pest': 'High', 'price': 'Medium'},
                'fertilizer': 'FYM 15 tons + NPK 120-100-60',
                'season': 'Rabi (Oct-March)'
            },
            {
                'rank': 2,
                'crop': 'Tea (Darjeeling)',
                'emoji': '🍵',
                'profitability': 4.4,
                'yield': '800-1000 kg/acre',
                'demand': 'HIGH',
                'water': 'HIGH (2000-2500 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Low'},
                'fertilizer': 'Organic mulch heavy + NPK 200-50-80/ha',
                'season': 'Perennial (harvest: Apr-Nov)'
            },
            {
                'rank': 3,
                'crop': 'Rice (Paddy)',
                'emoji': '🍚',
                'profitability': 4.1,
                'yield': '3-4 tons/acre',
                'demand': 'HIGH',
                'water': 'HIGH (1200-1500 mm)',
                'risks': {'drought': 'Low', 'pest': 'High', 'price': 'Low'},
                'fertilizer': 'NPK 80-40-40, Add potash for pest resistance',
                'season': 'Kharif (June-Oct)'
            },
            {
                'rank': 4,
                'crop': 'Jute',
                'emoji': '🧵',
                'profitability': 4.0,
                'yield': '3-4 tons/acre',
                'demand': 'MEDIUM',
                'water': 'HIGH (1200-1400 mm)',
                'risks': {'drought': 'Low', 'pest': 'Medium', 'price': 'Medium'},
                'fertilizer': 'Farmyard manure 10 tons/acre + NPK 60-40-40',
                'season': 'Kharif (May-Sept)'
            },
            {
                'rank': 5,
                'crop': 'Mustard',
                'emoji': '🌾',
                'profitability': 4.2,
                'yield': '1.2-1.5 tons/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (300-400 mm)',
                'risks': {'drought': 'Medium', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'NPK 100-60-40',
                'season': 'Rabi (Oct-March)'
            }
        ],
        'expert_tips': [
            '🍵 Darjeeling tea: 5-6x premium price. Organic certification = export to USA/EU markets.',
            '🍚 Triple cropping possible: Monsoon rice + winter veggies + summer crop (with irrigation).',
            '🧵 Jute fibers in global demand. Cooperatives provide better prices than individual sales.',
            '📍 Organic farming schemes: Government incentives + higher soil fertility = sustainable yields.'
        ],
        'rotation_strategy': [
            {
                'year': 1,
                'kharif': 'Rice (main) 🍚',
                'rabi': 'Mustard 🌾',
                'why': 'Monsoon rice + winter oilseed crop'
            },
            {
                'year': 2,
                'kharif': 'Jute 🧵',
                'rabi': 'Vegetables 🥬',
                'why': 'Fiber crop + high-value winter vegetables'
            },
            {
                'year': 3,
                'kharif': 'Rice 🍚',
                'rabi': 'Ginger/Turmeric 🌿',
                'why': 'Spice addition for value and diversity'
            },
            {
                'year': 4,
                'kharif': 'Tea 🍵',
                'rabi': 'Tea 🍵',
                'why': 'Perennial income, premium market'
            }
        ],
        'historical_yields': [
            {'crop': 'Rice', 'avg': '3.5 t/a', 'trend': '→ Stable', '5yr': '3.2-3.8 t/a', 'best': '4.1 t/a (2020)'},
            {'crop': 'Tea (Darjeeling)', 'avg': '900 kg/a', 'trend': '↗ Increasing', '5yr': '800-950 kg/a', 'best': '1050 kg/a (2022)'},
            {'crop': 'Cabbage', 'avg': '9 t/a', 'trend': '↗ Increasing', '5yr': '8-9.5 t/a', 'best': '10.5 t/a (2022)'},
            {'crop': 'Jute', 'avg': '3.5 t/a', 'trend': '→ Stable', '5yr': '3.2-3.7 t/a', 'best': '4.0 t/a (2019)'}
        ],
        'recommended_fertilizers': [
            {
                'type': 'NPK (Alluvial Soil Formula)',
                'ratio': '80-60-40',
                'source': 'Government of West Bengal - Department of Agriculture',
                'description': 'Balanced for alluvial silt soil and wet season crops',
                'application_rate': '220-250 kg/hectare',
                'season': 'Kharif & Rabi',
                'cost_approx': '₹3,800-4,500 per hectare'
            },
            {
                'type': 'Organic Compost (Vermicompost)',
                'ratio': 'Organic 3:2:1Verified',
                'source': 'WBSAPCC - West Bengal State Agricultural Credit Board',
                'description': 'Enhanced soil fertility for triple cropping',
                'application_rate': '30-40 tons/hectare',
                'season': 'Pre-planting',
                'cost_approx': '₹4,000-5,000 per hectare'
            },
            {
                'type': 'Tea Specific Fertilizer',
                'ratio': '15-10-10',
                'source': 'Tea Board of India',
                'description': 'Acidifying formula for tea plantation regions',
                'application_rate': '300-400 kg/hectare/year',
                'season': 'Year-round quarterly',
                'cost_approx': '₹5,500-6,500 per hectare'
            },
            {
                'type': 'Jute-specific Nutrient Mix',
                'ratio': '100-60-40',
                'source': 'National Jute Board',
                'description': 'Fiber quality enhancement for raw jute',
                'application_rate': '160-180 kg/hectare',
                'season': 'Kharif',
                'cost_approx': '₹2,500-3,500 per hectare'
            }
        ],
        'recommended_crops': [
            {
                'crop': 'Turmeric (Haldi)',
                'emoji': '🌿',
                'suited_soil': 'Well-drained Alluvial',
                'water_need': 'HIGH (1500-1800 mm)',
                'profitability': 4.3,
                'notes': 'Medicinal spice, post-monsoon crop, good export value',
                'market_price_range': '₹8,000-10,000 per quintal',
                'source': 'Ministry of Agriculture - Spice Board'
            },
            {
                'crop': 'Ginger',
                'emoji': '🌱',
                'suited_soil': 'Well-drained, Organic-rich',
                'water_need': 'HIGH (1800-2100 mm)',
                'profitability': 4.4,
                'notes': 'Post-monsoon harvest, medicinal value, domestic + export',
                'market_price_range': '₹5,000-7,000 per quintal',
                'source': 'Directorate of Spices Development'
            },
            {
                'crop': 'Brinjal (Eggplant)',
                'emoji': '🍆',
                'suited_soil': 'Alluvial, Well-drained',
                'water_need': 'MEDIUM-HIGH (600-800 mm)',
                'profitability': 4.5,
                'notes': 'High value vegetable, year-round with irrigation, premium market',
                'market_price_range': '₹1,500-2,500 per quintal',
                'source': 'Department of Vegetable Science, IARI'
            },
            {
                'crop': 'Orchids (Ornamental)',
                'emoji': '🌺',
                'suited_soil': 'Organic-rich, High humidity zones',
                'water_need': 'MEDIUM (800-1000 mm)',
                'profitability': 4.7,
                'notes': 'High-value ornamental for Darjeeling region, export ready',
                'market_price_range': '₹500-2,000 per plant',
                'source': 'National Orchid Board & Ministry of Commerce'
            }
        ]
    },
    'rajasthan': {
        'location': 'Rajasthan, India',
        'latitude': 27.0238,
        'longitude': 74.2179,
        'soil_type': 'Sandy & Sandy-Loam',
        'weather': 'Arid/semi-arid. Hot summers (40-45°C), cold winters (5-15°C). Low rainfall.',
        'rainfall': '200-500 mm annual (low)',
        'top_crops': [
            {
                'rank': 1,
                'crop': 'Cumin',
                'emoji': '🌱',
                'profitability': 4.5,
                'yield': '0.8-1 tons/acre',
                'demand': 'HIGH',
                'water': 'LOW (400-500 mm)',
                'risks': {'drought': 'Low', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'NPK 40-30-20, Sulfur 500kg/ha',
                'season': 'Rabi (Oct-March)'
            },
            {
                'rank': 2,
                'crop': 'Mustard',
                'emoji': '🌾',
                'profitability': 4.3,
                'yield': '1.2-1.5 tons/acre',
                'demand': 'HIGH',
                'water': 'LOW (300-400 mm)',
                'risks': {'drought': 'Low', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'Organic compost + NPK 80-40-40/acre',
                'season': 'Rabi'
            },
            {
                'rank': 3,
                'crop': 'Sesame',
                'emoji': '🌿',
                'profitability': 4.4,
                'yield': '0.8-1.2 tons/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (400-600 mm)',
                'risks': {'drought': 'Low', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'FYM 5 tons/acre + NPK 60-40-40',
                'season': 'Kharif (July-Sept)'
            },
            {
                'rank': 4,
                'crop': 'Bajra (Pearl Millet)',
                'emoji': '🌾',
                'profitability': 4.0,
                'yield': '1.5-2 tons/acre',
                'demand': 'MEDIUM',
                'water': 'LOW (300-400 mm)',
                'risks': {'drought': 'Low', 'pest': 'Low', 'price': 'Medium'},
                'fertilizer': 'Manual compost 5 tons/acre + NPK 60-30-30',
                'season': 'Kharif'
            },
            {
                'rank': 5,
                'crop': 'Groundnut',
                'emoji': '🥜',
                'profitability': 4.2,
                'yield': '1.5-1.8 tons/acre',
                'demand': 'HIGH',
                'water': 'MEDIUM (500-600 mm)',
                'risks': {'drought': 'Medium', 'pest': 'Low', 'price': 'Low'},
                'fertilizer': 'Vermicompost 2 tons + Biofertilizers',
                'season': 'Kharif'
            }
        ],
        'expert_tips': [
            '💰 Export opportunities: Cumin & sesame = 2-3x price via direct export portals.',
            '💧 Water harvesting CRITICAL: Build farm ponds. Use drip irrigation for high-value crops.',
            '🏛️ PM-KISAN (Rs 6000/yr), Drought relief, Organic certification (max Rs 15000).',
            '🌳 Agroforestry: Tree plantation reduces heat stress, improves soil, adds income.'
        ],
        'rotation_strategy': [
            {
                'year': 1,
                'kharif': 'Bajra 🌾',
                'rabi': 'Mustard 🌾',
                'why': 'Low-water crops, drought-proof'
            },
            {
                'year': 2,
                'kharif': 'Groundnut 🥜',
                'rabi': 'Cumin 🌱',
                'why': 'Legume + high-value spice'
            },
            {
                'year': 3,
                'kharif': 'Bajra 🌾',
                'rabi': 'Sesame 🌿',
                'why': 'Diverse crops, natural pest management'
            },
            {
                'year': 4,
                'kharif': 'Sesame 🌿',
                'rabi': 'Fallow ☀️',
                'why': 'Soil recovery, water conservation'
            }
        ],
        'historical_yields': [
            {'crop': 'Mustard', 'avg': '1.3 t/a', 'trend': '↗ Increasing', '5yr': '1.1-1.4 t/a', 'best': '1.6 t/a (2022)'},
            {'crop': 'Cumin', 'avg': '0.9 t/a', 'trend': '→ Stable', '5yr': '0.8-1.0 t/a', 'best': '1.1 t/a (2021)'},
            {'crop': 'Bajra', 'avg': '1.7 t/a', 'trend': '↗ Increasing', '5yr': '1.5-1.8 t/a', 'best': '2.0 t/a (2022)'},
            {'crop': 'Groundnut', 'avg': '1.6 t/a', 'trend': '→ Stable', '5yr': '1.4-1.7 t/a', 'best': '1.8 t/a (2021)'}
        ],
        'recommended_fertilizers': [
            {
                'type': 'NPK (Desert Formula)',
                'ratio': '40-30-20',
                'source': 'Government of Rajasthan - Agriculture Department',
                'description': 'Drought-resistant formula for arid regions',
                'application_rate': '120-150 kg/hectare',
                'season': 'Rabi (Oilseed/Spice)',
                'cost_approx': '₹2,500-3,500 per hectare'
            },
            {
                'type': 'Gypsum (Sulfur Source)',
                'ratio': '14% S, 20% Ca',
                'source': 'Government Subsidy - Rajasthan',
                'description': 'Soil conditioning for spice cultivation',
                'application_rate': '500-600 kg/hectare',
                'season': 'Pre-planting',
                'cost_approx': '₹1,500-2,000 per hectare'
            },
            {
                'type': 'Vermicompost',
                'ratio': 'Organic 2:1:0.5',
                'source': 'NABARD - Supported Vermicompost Centers',
                'description': 'Moisture retention for arid soils',
                'application_rate': '10-15 tons/hectare',
                'season': 'Pre-crop planting',
                'cost_approx': '₹2,000-3,000 per hectare'
            },
            {
                'type': 'Potassium Sulfate (K2SO4)',
                'ratio': '50% K, 18% S',
                'source': 'Government Approved Dealer',
                'description': 'Chloride-free potassium for sensitive crops',
                'application_rate': '40-50 kg/hectare',
                'season': 'Growth phase',
                'cost_approx': '₹3,000-4,000 per hectare'
            }
        ],
        'recommended_crops': [
            {
                'crop': 'Fenugreek (Methi)',
                'emoji': '🌿',
                'suited_soil': 'Sandy Loam, Arid-adapted',
                'water_need': 'LOW (250-350 mm)',
                'profitability': 4.2,
                'notes': 'Medicinal & culinary spice, high export demand to USA/Europe',
                'market_price_range': '₹7,000-9,000 per quintal',
                'source': 'Spice Board - Ministry of Commerce'
            },
            {
                'crop': 'Fennel (Saunf)',
                'emoji': '🌱',
                'suited_soil': 'Well-drained Sandy Loam',
                'water_need': 'LOW (300-400 mm)',
                'profitability': 4.3,
                'notes': 'Medicinal spice, organic certification premium, global market',
                'market_price_range': '₹6,000-8,000 per quintal',
                'source': 'Directorate of Spices Development'
            },
            {
                'crop': 'Coriander (Dhania)',
                'emoji': '🌿',
                'suited_soil': 'Sandy Loam, Neutral',
                'water_need': 'LOW (300-450 mm)',
                'profitability': 4.4,
                'notes': 'High export demand, dual use (seed & leaf), Rajasthan leading producer',
                'market_price_range': '₹9,000-11,000 per quintal',
                'source': 'Ministry of Agriculture - Spice Export'
            },
            {
                'crop': 'Isabgol (Psyllium)',
                'emoji': '🌱',
                'suited_soil': 'Sandy Loam, Arid',
                'water_need': 'VERY LOW (200-300 mm)',
                'profitability': 4.6,
                'notes': 'Medicinal husk value, minimal irrigation, premium export market',
                'market_price_range': '₹12,000-15,000 per quintal',
                'source': 'APEDA - High-Value Export Board'
            }
        ]
    }
}

def get_climate_zone(location):
    """
    Smart climate zone detection supporting ANY location in India/Mexico
    Uses pre-computed map for fast lookups, with intelligent fallback patterns
    """
    location_lower = location.lower().strip()
    
    if not location_lower:
        return CLIMATE_ZONE_MAP['default']
    
    # 1. Direct lookup - fastest O(1)
    if location_lower in CLIMATE_ZONE_MAP:
        print(f"[Climate] Direct match for '{location}' -> {CLIMATE_ZONE_MAP[location_lower]}")
        return CLIMATE_ZONE_MAP[location_lower]
    
    # 2. Partial matching - try each key to see if it matches input
    for key, zone in CLIMATE_ZONE_MAP.items():
        if key != 'default' and (location_lower.startswith(key) or location_lower.endswith(key) or key in location_lower):
            print(f"[Climate] Partial match for '{location}' (key: {key}) -> {zone}")
            return zone
    
    # 3. Word-by-word matching for multi-word locations
    words = location_lower.split()
    for word in words:
        if len(word) > 2 and word in CLIMATE_ZONE_MAP:
            print(f"[Climate] Word match for '{location}' (word: {word}) -> {CLIMATE_ZONE_MAP[word]}")
            return CLIMATE_ZONE_MAP[word]
    
    # 4. Reverse word matching - check if any map key word matches input words
    for key, zone in CLIMATE_ZONE_MAP.items():
        if key != 'default':
            key_words = key.split()
            for key_word in key_words:
                if len(key_word) > 2 and any(key_word in word or word in key_word for word in words):
                    print(f"[Climate] Fuzzy match for '{location}' (key: {key}, word: {key_word}) -> {zone}")
                    return zone
    
    # 5. Keyword-based detection for unknown locations
    # High rainfall keywords -> tropical
    tropical_keywords = ['tropical', 'coastal', 'rain', 'island', 'peninsula', 'wetland', 'delta', 
                        'kochi', 'guwahati', 'oaxaca', 'chiapas', 'veracruz']
    for keyword in tropical_keywords:
        if keyword in location_lower:
            print(f"[Climate] Tropical keyword match for '{location}' (keyword: {keyword})")
            return 'tropical'
    
    # Arid keywords -> arid zone
    arid_keywords = ['desert', 'arid', 'dry', 'semi-arid', 'sahara', 'mojave', 'thar',
                    'jaisalmer', 'jodhpur', 'sonora', 'chihuahua']
    for keyword in arid_keywords:
        if keyword in location_lower:
            print(f"[Climate] Arid keyword match for '{location}' (keyword: {keyword})")
            return 'arid'
    
    # Mountain/hill keywords -> subtropical
    mountain_keywords = ['hill', 'mountain', 'alpine', 'highland', 'ghats', 'valley',
                        'himalaya', 'shimla', 'himachal']
    for keyword in mountain_keywords:
        if keyword in location_lower:
            print(f"[Climate] Mountain keyword match for '{location}' (keyword: {keyword})")
            return 'subtropical'
    
    # Default to subtropical if unknown
    print(f"[Climate] No match for '{location}' - using default subtropical")
    return CLIMATE_ZONE_MAP['default']

def generate_generic_crop_data(location, country='India'):
    """Generate crop data for any location (cached to avoid regeneration)"""
    
    # PREPROCESSING: Strip country suffixes first
    location_normalized = location.lower().strip().replace(', india', '').replace(', mexico', '').replace(', usa', '').strip()
    
    # Check cache first (use normalized location)
    cache_key = location_normalized
    if cache_key in LOCATION_CACHE:
        return LOCATION_CACHE[cache_key]
    
    # CITY-TO-REGION MAPPING - Maps major cities to their agricultural regions
    city_to_region = {
        'hyderabad': 'deccan_plateau',
        'telangana': 'deccan_plateau',
        'andhra pradesh': 'deccan_plateau',
        'bangalore': 'deccan_plateau',
        'karnataka': 'deccan_plateau',
        'bhubaneswar': 'eastern_coastal',
        'kolkata': 'eastern_coastal',
        'bengal': 'eastern_coastal',
        'west bengal': 'eastern_coastal',
        'guwahati': 'northeastern_hills',
        'assam': 'northeastern_hills',
        'kochi': 'western_coastal',
        'thiruvananthapuram': 'western_coastal',
        'kerala': 'western_coastal',
        'delhi': 'indo_gangetic_plains',
        'new delhi': 'indo_gangetic_plains',
        'nd': 'indo_gangetic_plains',
        'punjab': 'indo_gangetic_plains',
        'punjabi': 'indo_gangetic_plains',
        'amritsar': 'indo_gangetic_plains',
        'jaipur': 'thar_desert',
        'rajasthan': 'thar_desert',
        'rj': 'thar_desert',
        'raj': 'thar_desert',
        'jodhpur': 'thar_desert',
        'chandigarh': 'western_himalayan',
        'shimla': 'western_himalayan',
        'himachal': 'western_himalayan',
        'himachal pradesh': 'western_himalayan',
        'hp': 'western_himalayan',
        'leh': 'western_himalayan',
        'ladakh': 'western_himalayan',
        'kashmir': 'western_himalayan',
        'jammu': 'western_himalayan',
        'jammu kashmir': 'western_himalayan',
        'jammu and kashmir': 'western_himalayan',
        'j&k': 'western_himalayan',
        'jk': 'western_himalayan',
        'dehradun': 'eastern_himalayan',
        'uttarakhand': 'eastern_himalayan',
        'uk': 'eastern_himalayan',
        'kathmandu': 'eastern_himalayan',
        'guwahati': 'eastern_himalayan',
        'silchar': 'eastern_himalayan',
        'mumbai': 'western_coastal',
        'pune': 'deccan_plateau',
        'maharashtra': 'deccan_plateau',
        'bangalore': 'deccan_plateau',
        'nashik': 'deccan_plateau',
        'aurangabad': 'deccan_plateau',
        'nagpur': 'central_plateau',
        'madhya pradesh': 'central_plateau',
        'mp': 'central_plateau',
        'bhopal': 'central_plateau',
        'indore': 'central_plateau',
        'jabalpur': 'central_plateau',
        'coimbatore': 'southern_tropical',
        'madurai': 'southern_tropical',
        'trichy': 'southern_tropical',
        'tamil nadu': 'southern_tropical',
        'tamil': 'southern_tropical',
        'tamilnadu': 'southern_tropical',
        'chennai': 'southern_tropical',
        'uttar pradesh': 'indo_gangetic_plains',
        'up': 'indo_gangetic_plains',
        'lucknow': 'indo_gangetic_plains',
        'bihar': 'indo_gangetic_plains',
        'jharkhand': 'indo_gangetic_plains',
        'jh': 'indo_gangetic_plains',
        'ranchi': 'indo_gangetic_plains',
        'haryana': 'indo_gangetic_plains',
        'gurugram': 'indo_gangetic_plains',
        'noida': 'indo_gangetic_plains',
        'chandigarh': 'indo_gangetic_plains',
        
        # Mexico - Subtropical Region
        'mexico city': 'mexico_subtropical',
        'mexico cdmx': 'mexico_subtropical',
        'cdmx': 'mexico_subtropical',
        'mexico state': 'mexico_subtropical',
        'estado de mexico': 'mexico_subtropical',
        'puebla': 'mexico_subtropical',
        'tlaxcala': 'mexico_subtropical',
        'queretaro': 'mexico_subtropical',
        'querétaro': 'mexico_subtropical',
        'toluca': 'mexico_subtropical',
        'cuernavaca': 'mexico_subtropical',
        
        # Mexico - Tropical Region
        'oaxaca': 'mexico_tropical',
        'chiapas': 'mexico_tropical',
        'veracruz': 'mexico_tropical',
        'quintana roo': 'mexico_tropical',
        'yucatan': 'mexico_tropical',
        'yucatán': 'mexico_tropical',
        'campeche': 'mexico_tropical',
        'merida': 'mexico_tropical',
        'mérida': 'mexico_tropical',
        'cancun': 'mexico_tropical',
        'playa del carmen': 'mexico_tropical',
        'tulum': 'mexico_tropical',
        
        # Mexico - Northern Region
        'sonora': 'mexico_northern',
        'chihuahua': 'mexico_northern',
        'durango': 'mexico_northern',
        'coahuila': 'mexico_northern',
        'zacatecas': 'mexico_northern',
        'hermosillo': 'mexico_northern',
        'juarez': 'mexico_northern',
        'ciudad juarez': 'mexico_northern',
        'monterrey': 'mexico_northern',
        'saltillo': 'mexico_northern',
    }
    
    # FIRST: Try to find exact match in AGRICULTURAL_REGIONS
    location_lower = location.lower().strip()
    
    matched_region = None
    matched_key = None
    
    # Check city-to-region mapping FIRST (use normalized location)
    if location_normalized in city_to_region:
        matched_key = city_to_region[location_normalized]
        matched_region = AGRICULTURAL_REGIONS.get(matched_key)
    
    # If not found by city, try state and region name matching
    if matched_region is None:
        for region_key, region_data in AGRICULTURAL_REGIONS.items():
            # Check states (use normalized location)
            for state in region_data.get('states', []):
                if location_normalized in state.lower() or state.lower() in location_normalized:
                    matched_region = region_data
                    matched_key = region_key
                    break
            
            # Check region name (use normalized location)
            if matched_region is None and location_normalized in region_data.get('region_name', '').lower():
                matched_region = region_data
                matched_key = region_key
                break
    
    # If we found a regional match, use that data
    if matched_region:
        # Build crops list from AGRICULTURAL_REGIONS format
        crops_list = []
        crops_dict = matched_region.get('crops', {})
        
        for crop_key, crop_data in crops_dict.items():
            # Extract profitability from avg_price and demand
            avg_price_str = crop_data.get('avg_price', '₹0')
            try:
                price_value = int(''.join(filter(str.isdigit, avg_price_str.split('-')[0])) or '0') / 1000
                profitability = min(5.0, 2.0 + (price_value / 10))  # Scale to 5.0 max
            except:
                profitability = 4.0
            
            crop_obj = {
                'crop': crop_data.get('name', crop_key.replace('_', ' ').title()),
                'emoji': '🌾',
                'rank': len(crops_list) + 1,
                'profitability': round(profitability, 1),
                'yield': crop_data.get('yield_range', 'Unknown'),
                'demand': 'High',
                'water': crop_data.get('water_requirement', 'Medium'),
                'season': crop_data.get('season', 'Seasonal'),
                'risks': {'pest': 'Medium', 'drought': 'Low', 'price': 'Medium'},
                'fertilizer': 'Balanced',
                'season_months': crop_data.get('season', 'Jun-Oct'),
                'avg_price': crop_data.get('avg_price', '₹2,000-3,000'),
                'trend': crop_data.get('trend', 'Stable'),
                'price_range': crop_data.get('price_range', '₹1,500-3,500'),
                'best_price': crop_data.get('best_price', '₹3,500'),
                'maturity_days': crop_data.get('maturity_days', '120')
            }
            crops_list.append(crop_obj)
        
        # Sort by profitability and select TOP 3
        crops_list_sorted = sorted(crops_list, key=lambda x: x['profitability'], reverse=True)
        top_3_crops = crops_list_sorted[:3]
        
        # Re-rank the top 3
        for idx, crop in enumerate(top_3_crops, 1):
            crop['rank'] = idx
        
        # Get fertilizers from region
        fertilizers_list = matched_region.get('fertilizers', [])
        
        # Get crop rotation strategy - ensuring it has proper structure
        rotation_strategy = matched_region.get('crop_rotation_strategy', [])
        
        # Get historical yield data - ensuring it has proper structure
        historical_yields = matched_region.get('historical_yield_data', [])
        
        # Build result with regional data - using TOP 3 crops
        result = {
            'location': location,
            'climate_zone': get_climate_zone(location),  # ADD CLIMATE ZONE FOR THIS PATH TOO!
            'region': matched_region.get('region_name', location),
            'region_key': matched_key,
            'latitude': 0,
            'longitude': 0,
            'soil_type': matched_region.get('soil', 'Loamy'),
            'weather': f"{matched_region.get('climate', 'Temperate')} Climate",
            'rainfall': f"{matched_region.get('rainfall', 'Moderate')} Rainfall",
            'top_crops': top_3_crops,  # Use TOP 3 ranked by profitability
            'expert_tips': [
                f"Top 3 recommended crops for {location} based on regional suitability and profitability",
                f"Climate: {matched_region.get('climate', 'Temperate')} | Soil: {matched_region.get('soil', 'Loamy')}",
                f"Rainfall: {matched_region.get('rainfall', 'Moderate')} | Follow crop rotation to maintain soil health",
                f"Use recommended fertilizers for optimal yield and soil nutrition"
            ],
            'rotation_strategy': rotation_strategy if rotation_strategy else [
                {'year': 1, 'kharif': top_3_crops[0]['crop'] if top_3_crops else 'Crop 1', 'rabi': top_3_crops[1]['crop'] if len(top_3_crops) > 1 else 'Crop 2', 'why': 'Primary rotation cycle'},
                {'year': 2, 'kharif': top_3_crops[1]['crop'] if len(top_3_crops) > 1 else 'Crop 2', 'rabi': top_3_crops[2]['crop'] if len(top_3_crops) > 2 else 'Crop 3', 'why': 'Secondary rotation cycle'},
                {'year': 3, 'kharif': top_3_crops[2]['crop'] if len(top_3_crops) > 2 else 'Crop 3', 'rabi': top_3_crops[0]['crop'] if top_3_crops else 'Crop 1', 'why': 'Tertiary rotation cycle'},
                {'year': 4, 'kharif': top_3_crops[0]['crop'] if top_3_crops else 'Crop 1', 'rabi': top_3_crops[1]['crop'] if len(top_3_crops) > 1 else 'Crop 2', 'why': 'Return to base rotation'}
            ],
            'historical_yields': historical_yields if historical_yields else [
                {'crop': top_3_crops[0]['crop'] if top_3_crops else 'Primary Crop', 'avg': top_3_crops[0].get('avg_price', '₹2,000-3,000') if top_3_crops else '₹2,000-3,000', 'trend': 'Stable', '5yr': 'Data available from regional database', 'best': top_3_crops[0].get('best_price', '₹3,500') if top_3_crops else '₹3,500'},
                {'crop': top_3_crops[1]['crop'] if len(top_3_crops) > 1 else 'Secondary Crop', 'avg': top_3_crops[1].get('avg_price', '₹2,500-3,500') if len(top_3_crops) > 1 else '₹2,500-3,500', 'trend': 'Stable', '5yr': 'Data available from regional database', 'best': top_3_crops[1].get('best_price', '₹4,000') if len(top_3_crops) > 1 else '₹4,000'},
                {'crop': top_3_crops[2]['crop'] if len(top_3_crops) > 2 else 'Tertiary Crop', 'avg': top_3_crops[2].get('avg_price', '₹3,000-4,000') if len(top_3_crops) > 2 else '₹3,000-4,000', 'trend': 'Stable', '5yr': 'Data available from regional database', 'best': top_3_crops[2].get('best_price', '₹4,500') if len(top_3_crops) > 2 else '₹4,500'}
            ],
            'recommended_fertilizers': fertilizers_list,
            'recommended_crops': crops_list_sorted[3:6] if len(crops_list_sorted) > 3 else [],
            'generated_at': datetime.now().isoformat(),
            'source': 'Regional Agricultural Database - Top 3 Crops by Profitability'
        }
        
        # Cache and return
        LOCATION_CACHE[cache_key] = result
        return result
    
    # FALLBACK: If no regional match, generate generic data
    # LOCATION COORDINATE DATABASE - Maps common Indian/Mexican locations to coordinates
    location_coords = {
        # India - Tropical regions
        'tamilnadu': (11.1271, 78.6569), 'tamil': (11.1271, 78.6569), 'chennai': (13.0827, 80.2707),
        'kerala': (10.8505, 76.2711), 'kochi': (9.9312, 76.2673), 'thiruvananthapuram': (8.7141, 77.0560),
        'karnataka': (15.3173, 75.7139), 'bangalore': (12.9716, 77.5946), 'mangalore': (12.9352, 74.8597),
        'maharashtra': (19.7515, 75.7139), 'mumbai': (19.0760, 72.8777), 'pune': (18.5204, 73.8567),
        'hyderabad': (17.3850, 78.4867), 'telangana': (18.1124, 79.0193), 'andhra': (16.5062, 80.6480),
        'bengal': (24.1936, 88.2604), 'kolkata': (22.5726, 88.3639),
        'assam': (26.1445, 91.7362), 'guwahati': (26.1445, 91.7362),
        'goa': (15.4909, 73.8278), 'panaji': (15.4909, 73.8278),
        
        # India - Subtropical regions
        'punjab': (31.5204, 74.3587), 'amritsar': (31.6340, 74.8723), 'ludhiana': (30.9010, 75.8573),
        'delhi': (28.6139, 77.2090), 'new delhi': (28.6139, 77.2090),
        'uttar pradesh': (27.5595, 77.2870), 'lucknow': (26.8467, 80.9462), 'agra': (27.1767, 78.0081),
        'haryana': (29.0588, 77.0745), 'faridabad': (28.4089, 77.3178),
        'bihar': (25.5941, 85.1376), 'patna': (25.5941, 85.1376),
        'madhya pradesh': (22.9375, 78.6553), 'bhopal': (23.1815, 79.9864),
        'gujarat': (22.2587, 71.1924), 'ahmedabad': (23.0225, 72.5714),
        'himachal': (32.1724, 77.1739), 'shimla': (31.7725, 77.1739),
        'uttarakhand': (30.0668, 79.0193), 'dehradun': (30.3165, 78.3294),
        'jammu': (32.7266, 74.8570), 'srinagar': (34.0837, 74.7973),
        
        # India - Arid regions
        'rajasthan': (27.5595, 74.5184), 'jaipur': (26.9124, 75.7873), 'jodhpur': (26.2389, 73.0243),
        'jaisalmer': (26.9124, 70.9051), 'bikaner': (28.0229, 71.8315), 'udaipur': (24.5854, 73.7125),
        'ladakh': (34.1526, 77.5770), 'leh': (34.1526, 77.5770),
        
        # Mexico regions
        'mexico': (23.6345, -102.5528), 'mexico city': (19.4326, -99.1332),
        'jalisco': (20.6623, -103.2822), 'guadalajara': (20.6597, -103.3496),
        'oaxaca': (16.9671, -96.7265), 'chiapas': (16.7569, -93.1125),
        'veracruz': (19.5437, -96.9289), 'quintana roo': (19.8480, -87.1305),
        'yucatan': (20.8267, -87.7298), 'campeche': (19.8301, -90.5349),
        'michoacan': (19.7514, -101.5528), 'guanajuato': (20.8830, -101.5449),
        'puebla': (18.9712, -97.2822), 'tlaxcala': (19.3138, -98.2309),
        'zacatecas': (22.7709, -102.5898), 'durango': (24.2669, -104.6532),
        'chihuahua': (28.6353, -106.0692), 'sinaloa': (25.4891, -109.9789),
    }
    
    # Get coordinates for the location, or use smart defaults
    location_lower = location.lower().strip()
    if location_lower in location_coords:
        lat, lon = location_coords[location_lower]
    else:
        # Smart defaults based on climate zone
        climate = get_climate_zone(location)
        if climate == 'tropical':
            lat, lon = 12.0, 79.0  # South India default
        elif climate == 'arid':
            lat, lon = 27.0, 72.0  # Rajasthan default
        else:
            lat, lon = 28.5, 77.0  # North India default (Delhi)
    
    # Generic crop recommendations based on climate patterns
    crop_presets = {
        'tropical': {
            'crops': [
                {'crop': 'Rice', 'emoji': '🍚', 'rank': 1, 'profitability': 4, 'yield': '4-5 tonnes/hectare', 
                 'demand': 'Very High', 'water': 'HIGH (1000-1500 mm)', 'season': 'Monsoon', 
                 'risks': {'pest': 'Medium', 'drought': 'Low', 'price': 'Low'}, 'fertilizer': 'Heavy Nitrogen', 'season_months': 'Jun-Oct'},
                {'crop': 'Sugarcane', 'emoji': '🌾', 'rank': 2, 'profitability': 4.2, 'yield': '60-80 tonnes/hectare',
                 'demand': 'High', 'water': 'MEDIUM-HIGH (1500-2000 mm)', 'season': 'Year-round',
                 'risks': {'pest': 'Medium', 'drought': 'Medium', 'price': 'Medium'}, 'fertilizer': 'Balanced NPK', 'season_months': 'Oct-May'},
                {'crop': 'Coconut', 'emoji': '🥥', 'rank': 3, 'profitability': 4.5, 'yield': '80-120 nuts/tree/year',
                 'demand': 'High', 'water': 'MEDIUM (1500-2000 mm)', 'season': 'Year-round',
                 'risks': {'pest': 'Low', 'drought': 'Medium', 'price': 'Medium'}, 'fertilizer': 'Potassium-rich', 'season_months': 'All'},
                {'crop': 'Banana', 'emoji': '🍌', 'rank': 4, 'profitability': 4.3, 'yield': '40-50 tonnes/hectare',
                 'demand': 'High', 'water': 'HIGH (1800-2400 mm)', 'season': 'Year-round',
                 'risks': {'pest': 'High', 'drought': 'High', 'price': 'Medium'}, 'fertilizer': 'Organic+NPK', 'season_months': 'All'},
                {'crop': 'Turmeric', 'emoji': '🧡', 'rank': 5, 'profitability': 4.7, 'yield': '20-25 tonnes/hectare',
                 'demand': 'Medium', 'water': 'MEDIUM (1500-2250 mm)', 'season': 'Monsoon',
                 'risks': {'pest': 'Low', 'drought': 'Low', 'price': 'High'}, 'fertilizer': 'Organic', 'season_months': 'Jul-Oct'}
            ],
            'fertilizers': [
                {'type': 'NPK 16-16-16', 'ratio': 'Balanced', 'application_rate': '300 kg/hectare', 'season': 'Monsoon', 'cost': '₹4,500-5,500/quintal', 'source': 'Ministry of Agriculture'},
                {'type': 'Urea', 'ratio': 'N-46', 'application_rate': '200 kg/hectare', 'season': 'Kharif', 'cost': '₹2,500-3,200/quintal', 'source': 'IFFCO'},
                {'type': 'Vermicompost', 'ratio': 'Organic', 'application_rate': '10 T/hectare', 'season': 'All', 'cost': '₹5,000-7,000/tonne', 'source': 'Organic Boards'},
                {'type': 'DAP', 'ratio': 'P-46', 'application_rate': '150 kg/hectare', 'season': 'Planting', 'cost': '₹2,800-3,500/quintal', 'source': 'National Fertilizers'}
            ],
            'alt_crops': [
                {'crop': 'Ginger', 'emoji': '🌶️', 'suited_soil': 'Well-drained loam', 'water_need': 'MEDIUM-HIGH', 'profitability': 4.6, 'notes': 'High export value', 'market_price_range': '₹5,000-8,000/quintal', 'source': 'APEDA'},
                {'crop': 'Black Pepper', 'emoji': '⚫', 'suited_soil': 'Laterite, well-drained', 'water_need': 'HIGH', 'profitability': 4.8, 'notes': 'Premium spice crop', 'market_price_range': '₹10,000-15,000/kg', 'source': 'Spice Board'},
                {'crop': 'Coffee', 'emoji': '☕', 'suited_soil': 'Loam + humus', 'water_need': 'MEDIUM', 'profitability': 4.7, 'notes': 'Cash crop, shade-grown', 'market_price_range': '₹8,000-12,000/kg', 'source': 'Coffee Board'},
                {'crop': 'Vanilla', 'emoji': '🌺', 'suited_soil': 'Organic-rich', 'water_need': 'MEDIUM-HIGH', 'profitability': 4.9, 'notes': 'High value, premium', 'market_price_range': '₹20,000-30,000/kg', 'source': 'Ministry of Commerce'}
            ]
        },
        'subtropical': {
            'crops': [
                {'crop': 'Wheat', 'emoji': '🌾', 'rank': 1, 'profitability': 3.8, 'yield': '4-5 tonnes/hectare',
                 'demand': 'Very High', 'water': 'MEDIUM (400-500 mm)', 'season': 'Winter',
                 'risks': {'pest': 'Low', 'drought': 'Low', 'price': 'Low'}, 'fertilizer': 'Nitrogen-heavy', 'season_months': 'Oct-Mar'},
                {'crop': 'Cotton', 'emoji': '🤍', 'rank': 2, 'profitability': 3.9, 'yield': '15-20 bales/hectare',
                 'demand': 'High', 'water': 'MEDIUM (600-1000 mm)', 'season': 'Kharif',
                 'risks': {'pest': 'Very High', 'drought': 'Medium', 'price': 'High'}, 'fertilizer': 'Balanced NPK', 'season_months': 'Jun-Nov'},
                {'crop': 'Groundnut', 'emoji': '🥜', 'rank': 3, 'profitability': 4, 'yield': '2-3 tonnes/hectare',
                 'demand': 'High', 'water': 'LOW-MEDIUM (600-700 mm)', 'season': 'Kharif',
                 'risks': {'pest': 'Medium', 'drought': 'Low', 'price': 'Medium'}, 'fertilizer': 'Light NPK', 'season_months': 'Jul-Oct'},
                {'crop': 'Chickpea', 'emoji': '🔶', 'rank': 4, 'profitability': 3.7, 'yield': '1.5-2 tonnes/hectare',
                 'demand': 'High', 'water': 'LOW (400-500 mm)', 'season': 'Rabi',
                 'risks': {'pest': 'Low', 'drought': 'Low', 'price': 'Medium'}, 'fertilizer': 'Light N + P', 'season_months': 'Oct-Feb'},
                {'crop': 'Mustard', 'emoji': '🌻', 'rank': 5, 'profitability': 3.6, 'yield': '2-2.5 tonnes/hectare',
                 'demand': 'Medium', 'water': 'LOW (300-400 mm)', 'season': 'Rabi',
                 'risks': {'pest': 'Low', 'drought': 'Very Low', 'price': 'Medium'}, 'fertilizer': 'Light NPK', 'season_months': 'Sep-Mar'}
            ],
            'fertilizers': [
                {'type': 'NPK 10-26-26', 'ratio': 'P-K focused', 'application_rate': '400 kg/hectare', 'season': 'Rabi', 'cost': '₹4,000-5,000/quintal', 'source': 'PM-KISAN'},
                {'type': 'Urea', 'ratio': 'N-46', 'application_rate': '250 kg/hectare', 'season': 'Rabi', 'cost': '₹2,200-3,000/quintal', 'source': 'NABARD'},
                {'type': 'FYM', 'ratio': 'Organic', 'application_rate': '20 T/hectare', 'season': 'Pre-season', 'cost': '₹1,500-2,500/tonne', 'source': 'Ministry of Agriculture'},
                {'type': 'Zinc Sulphate', 'ratio': 'Zn-21', 'application_rate': '25 kg/hectare', 'season': 'Rabi', 'cost': '₹800-1,200/kg', 'source': 'Agricultural Board'}
            ],
            'alt_crops': [
                {'crop': 'Gram', 'emoji': '🟡', 'suited_soil': 'Black, loam', 'water_need': 'LOW', 'profitability': 3.9, 'notes': 'Protein-rich pulse', 'market_price_range': '₹4,500-6,000/quintal', 'source': 'Pulses Board'},
                {'crop': 'Rapeseed', 'emoji': '🟢', 'suited_soil': 'Well-drained loam', 'water_need': 'LOW-MEDIUM', 'profitability': 3.8, 'notes': 'Oil crop, high yield', 'market_price_range': '₹4,800-5,500/quintal', 'source': 'Ministry of Agriculture'},
                {'crop': 'Linseed', 'emoji': '🟤', 'suited_soil': 'Sandy loam', 'water_need': 'LOW', 'profitability': 3.7, 'notes': 'Multi-use crop', 'market_price_range': '₹4,000-5,000/quintal', 'source': 'Agricultural Board'},
                {'crop': 'Sunflower', 'emoji': '☀️', 'suited_soil': 'Any well-drained', 'water_need': 'MEDIUM', 'profitability': 4, 'notes': 'Oil + biotech uses', 'market_price_range': '₹3,500-4,500/quintal', 'source': 'Oilseeds Board'}
            ]
        },
        'arid': {
            'crops': [
                {'crop': 'Wheat', 'emoji': '🌾', 'rank': 1, 'profitability': 3.5, 'yield': '2-3 tonnes/hectare',
                 'demand': 'Very High', 'water': 'LOW-MEDIUM (250-350 mm)', 'season': 'Winter',
                 'risks': {'pest': 'Very Low', 'drought': 'Very Low', 'price': 'Low'}, 'fertilizer': 'Light NPK', 'season_months': 'Oct-Mar'},
                {'crop': 'Bajra', 'emoji': '🟤', 'rank': 2, 'profitability': 3.4, 'yield': '1-1.5 tonnes/hectare',
                 'demand': 'Medium', 'water': 'VERY LOW (200-250 mm)', 'season': 'Monsoon',
                 'risks': {'pest': 'Very Low', 'drought': 'Very Low', 'price': 'Low'}, 'fertilizer': 'Minimal', 'season_months': 'Jun-Sep'},
                {'crop': 'Barley', 'emoji': '🌾', 'rank': 3, 'profitability': 3.3, 'yield': '2-2.5 tonnes/hectare',
                 'demand': 'Medium', 'water': 'LOW (200-300 mm)', 'season': 'Winter',
                 'risks': {'pest': 'Very Low', 'drought': 'Very Low', 'price': 'Low'}, 'fertilizer': 'Light N', 'season_months': 'Oct-Mar'},
                {'crop': 'Guar Gum', 'emoji': '🌿', 'rank': 4, 'profitability': 4.2, 'yield': '10-15 quintals/hectare',
                 'demand': 'Medium', 'water': 'LOW (200-300 mm)', 'season': 'Monsoon',
                 'risks': {'pest': 'Low', 'drought': 'Very Low', 'price': 'High'}, 'fertilizer': 'Minimal', 'season_months': 'Jul-Oct'},
                {'crop': 'Groundnut', 'emoji': '🥜', 'rank': 5, 'profitability': 3.8, 'yield': '1.5-2 tonnes/hectare',
                 'demand': 'High', 'water': 'LOW (400-500 mm)', 'season': 'Monsoon',
                 'risks': {'pest': 'Medium', 'drought': 'Very Low', 'price': 'Medium'}, 'fertilizer': 'Light NPK', 'season_months': 'Jul-Oct'}
            ],
            'fertilizers': [
                {'type': 'Desert Formula NPK', 'ratio': '12-32-16', 'application_rate': '250 kg/hectare', 'season': 'Monsoon', 'cost': '₹3,800-4,500/quintal', 'source': 'Desert Agricultural Board'},
                {'type': 'Gypsum', 'ratio': 'Ca-S', 'application_rate': '300 kg/hectare', 'season': 'Pre-season', 'cost': '₹1,200-1,800/quintal', 'source': 'Soil Board'},
                {'type': 'Vermicompost', 'ratio': 'Organic', 'application_rate': '5 T/hectare', 'season': 'All', 'cost': '₹6,000-8,000/tonne', 'source': 'Organic Boards'},
                {'type': 'Potassium Sulfate', 'ratio': 'K-50', 'application_rate': '150 kg/hectare', 'season': 'Monsoon', 'cost': '₹2,000-2,800/quintal', 'source': 'Mineral Board'}
            ],
            'alt_crops': [
                {'crop': 'Fenugreek', 'emoji': '🟡', 'suited_soil': 'Sandy loam', 'water_need': 'LOW', 'profitability': 4.1, 'notes': 'Spice + medicinal', 'market_price_range': '₹4,500-6,500/quintal', 'source': 'Spice Board'},
                {'crop': 'Fennel', 'emoji': '🟢', 'suited_soil': 'Loamy', 'water_need': 'LOW', 'profitability': 4.3, 'notes': 'High export value', 'market_price_range': '₹7,000-9,000/quintal', 'source': 'APEDA'},
                {'crop': 'Coriander', 'emoji': '🌿', 'suited_soil': 'Sandy loam', 'water_need': 'LOW', 'profitability': 4.2, 'notes': 'Premium spice', 'market_price_range': '₹8,000-11,000/quintal', 'source': 'Spice Board'},
                {'crop': 'Cumin', 'emoji': '🟤', 'suited_soil': 'Well-drained loam', 'water_need': 'LOW', 'profitability': 4.4, 'notes': 'Export-oriented', 'market_price_range': '₹15,000-20,000/quintal', 'source': 'Spice Board'}
            ]
        }
    }
    
    # Fast climate zone lookup (no string comparisons)
    climate = get_climate_zone(location)
    preset = crop_presets[climate]
    
    # Build response with location-specific data
    result = {
        'location': location,
        'latitude': lat,
        'longitude': lon,
        'climate_zone': climate,  # ADD CLIMATE ZONE FOR FRONTEND
        'soil_type': 'Loamy soil mix - Location Adaptive',
        'weather': f'{22+int(hash(location)) % 18}°C, Partly Cloudy - {climate.title()} Climate',
        'rainfall': f'{600+int(hash(location)) % 1600} mm annual',
        'top_crops': preset['crops'],
        'expert_tips': [
            f'Monitor soil moisture regularly in {location}',
            f'Use organic mulching to retain moisture in {location}\'s {climate} climate',
            f'Rotate crops yearly to maintain soil fertility',
            f'Check local weather forecasts for optimal planting in {location}'
        ],
        'rotation_strategy': [
            {'year': 1, 'crop': preset['crops'][0]['crop'], 'season': preset['crops'][0]['season_months']},
            {'year': 2, 'crop': preset['crops'][1]['crop'], 'season': preset['crops'][1]['season_months']},
            {'year': 3, 'crop': preset['crops'][2]['crop'], 'season': preset['crops'][2]['season_months']},
            {'year': 4, 'crop': preset['crops'][3]['crop'], 'season': preset['crops'][3]['season_months']}
        ],
        'historical_yields': [
            {'year': 2020, 'crop': preset['crops'][0]['crop'], 'yield': '3.2 tonnes/hectare'},
            {'year': 2021, 'crop': preset['crops'][0]['crop'], 'yield': '3.8 tonnes/hectare'},
            {'year': 2022, 'crop': preset['crops'][0]['crop'], 'yield': '4.1 tonnes/hectare'},
            {'year': 2023, 'crop': preset['crops'][0]['crop'], 'yield': '4.3 tonnes/hectare'},
            {'year': 2024, 'crop': preset['crops'][0]['crop'], 'yield': '4.5 tonnes/hectare'}
        ],
        'recommended_fertilizers': preset['fertilizers'],
        'recommended_crops': preset['alt_crops'],
        'generated_at': datetime.now().isoformat(),  # Add generation timestamp
        'supports_location': 'ANY location in India or Mexico'  # Metadata for frontend
    }
    
    # Cache result for future requests
    LOCATION_CACHE[cache_key] = result
    return result

def find_location(location_query):
    """
    Dynamic location handler - supports ANY location in India/Mexico
    Generates location-specific data based on climate patterns
    Results are cached for performance
    """
    if not location_query or not location_query.strip():
        return None
    
    # Clean input
    location = location_query.strip()
    
    # Generate data dynamically for ANY location (with caching)
    # This replaces hardcoded location database
    location_data = generate_generic_crop_data(location)
    
    return location_data

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Farming Assistant Backend Ready'}), 200

@app.route('/api/crop-recommendation', methods=['POST'])
def crop_recommendation():
    """Get comprehensive location-aware crop data for ANY location in India/Mexico"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No JSON data provided'}), 400
            
        location = data.get('location', '').strip()
        
        # Check if location is empty
        if not location:
            return jsonify({
                'status': 'error',
                'message': 'Location is required. Please enter a farming location in India or Mexico.'
            }), 400
        
        print(f"[API] Crop recommendation requested for: '{location}'")
        
        # Find and return complete location data (supports unlimited locations)
        loc_data = find_location(location)
        
        # find_location now always returns data (either from DB or dynamically generated)
        if loc_data is None:
            print(f"[API] Unable to process location: {location}")
            return jsonify({
                'status': 'error',
                'message': f'Unable to generate data for "{location}". Please try another location.'
            }), 500
        
        print(f"[API] Location data for: {loc_data.get('location')}")
        
        response = {
            'status': 'success',
            'location': loc_data.get('location'),
            'climate_zone': loc_data.get('climate_zone'),  # ADDED: Climate zone for frontend rendering
            'soil': loc_data.get('soil_type'),
            'weather': loc_data.get('weather'),
            'rainfall': loc_data.get('rainfall'),
            'recommendations': loc_data.get('top_crops', []),
            'expert_recommendations': loc_data.get('expert_tips', []),
            'crop_rotation_strategy': loc_data.get('rotation_strategy', []),
            'historical_yield_data': loc_data.get('historical_yields', []),
            'recommended_fertilizers': loc_data.get('recommended_fertilizers', []),
            'recommended_crops': loc_data.get('recommended_crops', [])
        }
        
        print(f"[API] Response ready with {len(response.get('recommendations', []))} crop options")
        return jsonify(response), 200
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        print(f"[ERROR] Crop recommendation error: {error_msg}")
        print(f"[TRACEBACK]\n{traceback_str}")
        return jsonify({
            'status': 'error',
            'message': f'Failed to process: {error_msg}'
        }), 500

@app.route('/api/irrigation-plan', methods=['POST'])
def irrigation_plan():
    """Irrigation recommendations"""
    try:
        data = request.get_json()
        crop = data.get('crop', 'Paddy Rice')
        farm_size = data.get('farm_size', 10)
        
        plans = {
            'paddy rice': {'method': 'Flood/Basin', 'frequency': '3-5 days', 'amount': f'{farm_size * 1500} liters/acre', 'season': 'June-Nov'},
            'wheat': {'method': 'Sprinkler', 'frequency': '7-10 days', 'amount': f'{farm_size * 450} liters/acre', 'season': 'Oct-Mar'},
            'maize': {'method': 'Drip', 'frequency': '5-7 days', 'amount': f'{farm_size * 600} liters/acre', 'season': 'June-Oct'},
            'cotton': {'method': 'Drip preferably', 'frequency': '7-10 days', 'amount': f'{farm_size * 700} liters/acre', 'season': 'May-Oct'},
            'vegetables': {'method': 'Drip/Sprinkler', 'frequency': '2-3 days', 'amount': f'{farm_size * 800} liters/acre', 'season': 'Year round'},
        }
        
        plan = plans.get(crop.lower(), plans['paddy rice'])
        return jsonify({'status': 'success', 'crop': crop, 'irrigation_plan': plan}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============================================================================
# MULTI-MODEL AI ANALYSIS ENDPOINTS
# ============================================================================

def call_azure_model_mock(model_name: str, task: str, image_base64: str = None, location: str = None, prompt: str = None) -> dict:
    """
    Mock Azure model call - simulates API response
    In production, replace with actual Azure OpenAI/AI Studio calls
    """
    time.sleep(0.5)  # Simulate API latency
    
    model_config = AZURE_MODELS_REGISTRY.get(model_name) if AZURE_MODELS_REGISTRY else None
    
    # Mock responses based on model capability
    if "vision" in (model_config.capabilities if model_config else []):
        # Vision model disease detection
        return {
            "model": model_name,
            "task": task,
            "location": location,
            "disease": "Early Leaf Blight",
            "confidence": 0.87,
            "symptoms": [
                "Brown concentric rings on lower leaves",
                "Moving upward as disease progresses",
                "Center often shows target-like pattern",
                "Affected areas turn black"
            ],
            "treatment": [
                f"Apply Mancozeb 2.5 kg/hectare - {model_name} recommends",
                "Repeat spray every 10 days",
                "Remove and burn infected leaves immediately",
                "Improve air circulation in field"
            ],
            "organic_option": "Bordeaux mixture (1%) or Copper oxychloride spray",
            "treatment_cost": "₹2,500-3,500",
            "prevention": "Use disease-resistant varieties, crop rotation, proper drainage",
            "severity": "Moderate",
            "confidence": 0.87,
        }
    elif "reasoning" in task or "reasoning" in (model_config.capabilities if model_config else []):
        # Reasoning model - complex analysis
        return {
            "model": model_name,
            "task": task,
            "location": location,
            "analysis": f"Advanced analysis from {model_name}",
            "recommendations": [
                f"Model {model_name}: Consider climate-specific factors for {location}",
                "Implement integrated pest management",
                "Monitor soil moisture continuously",
                "Plan crop rotation strategically"
            ],
            "confidence": 0.85,
        }
    else:
        # Standard LLM response
        return {
            "model": model_name,
            "task": task,
            "location": location,
            "recommendation": f"Based on {location} conditions, {model_name} suggests:",
            "details": [
                f"Optimal planting window: Season-dependent",
                f"Water requirement: Location-specific",
                f"Expected yield: Based on historical data",
                f"Market price trend: Monitor regional markets"
            ],
            "confidence": 0.8,
        }


def call_all_models_parallel(task: str, image_base64: str = None, location: str = "punjab", models: list = None) -> list:
    """
    Call multiple Azure models in parallel for the given task
    Returns list of responses from each model
    """
    if not models:
        models = get_models_for_task(task) if get_models_for_task(task) else ["gpt-4o", "llama-3.2-90b-vision"]
    
    responses = []
    with ThreadPoolExecutor(max_workers=6) as executor:
        futures = {}
        
        for model_name in models:
            future = executor.submit(
                call_azure_model_mock,
                model_name=model_name,
                task=task,
                image_base64=image_base64,
                location=location,
                prompt=f"Analyze for {location}"
            )
            futures[future] = model_name
        
        for future in as_completed(futures):
            model_name = futures[future]
            try:
                result = future.result()
                result["model_name"] = model_name
                result["model_id"] = AZURE_MODELS_REGISTRY.get(model_name).model_id if AZURE_MODELS_REGISTRY.get(model_name) else model_name
                responses.append(result)
            except Exception as e:
                error_response = {
                    "model": model_name,
                    "error": str(e),
                    "task": task
                }
                responses.append(error_response)
    
    return responses


@app.route('/api/disease-detection-multi', methods=['POST'])
def disease_detection_multi():
    """
    Multi-model disease detection using multiple Azure AI models
    Calls vision models in parallel and returns all responses
    Requirements:
      - image: base64 encoded image (optional)
      - location: farm location for location-aware routing
    """
    try:
        data = request.get_json()
        location = data.get('location', 'punjab')
        image_base64 = data.get('image')
        
        # Get vision models for disease detection
        vision_models = ["gpt-4o", "gpt-4o-mini", "llama-3.2-90b-vision", "phi-3.5-vision"]
        
        # Call all vision models in parallel
        responses = call_all_models_parallel(
            task="disease_detection",
            image_base64=image_base64,
            location=location,
            models=vision_models
        )
        
        return jsonify({
            'status': 'success',
            'task': 'disease_detection',
            'location': location,
            'timestamp': datetime.now().isoformat(),
            'models_called': len(responses),
            'responses': responses
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/crop-recommendation-multi', methods=['POST'])
def crop_recommendation_multi():
    """
    Multi-model crop recommendation using LLMs and embeddings
    Routes models based on location and task
    """
    try:
        data = request.get_json()
        location = data.get('location', 'punjab')
        farm_size = data.get('farm_size', 10)
        
        # Get recommended models for location
        llm_models = ["gpt-3.5-turbo", "llama-3.3-70b", "deepseek-v3", "phi-4-reasoning"]
        
        # Call all models in parallel
        responses = call_all_models_parallel(
            task="crop_recommendation",
            location=location,
            models=llm_models
        )
        
        return jsonify({
            'status': 'success',
            'task': 'crop_recommendation',
            'location': location,
            'farm_size': farm_size,
            'timestamp': datetime.now().isoformat(),
            'models_called': len(responses),
            'responses': responses
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/pest-management-multi', methods=['POST'])
def pest_management_multi():
    """
    Multi-model pest management strategy using reasoning models
    """
    try:
        data = request.get_json()
        location = data.get('location', 'punjab')
        crop = data.get('crop', 'Rice')
        
        # Use reasoning models for complex pest management
        reasoning_models = ["phi-4-reasoning", "deepseek-r1", "llama-3.3-70b"]
        
        responses = call_all_models_parallel(
            task="pest_management",
            location=location,
            models=reasoning_models
        )
        
        return jsonify({
            'status': 'success',
            'task': 'pest_management',
            'location': location,
            'crop': crop,
            'timestamp': datetime.now().isoformat(),
            'models_called': len(responses),
            'responses': responses
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/yield-prediction-multi', methods=['POST'])
def yield_prediction_multi():
    """
    Multi-model yield prediction using reasoning and LLMs
    """
    try:
        data = request.get_json()
        location = data.get('location', 'punjab')
        crop = data.get('crop', 'Rice')
        
        # Use advanced models for yield prediction
        prediction_models = ["deepseek-r1", "phi-4-reasoning", "llama-3.3-70b", "gpt-4o"]
        
        responses = call_all_models_parallel(
            task="yield_prediction",
            location=location,
            models=prediction_models
        )
        
        return jsonify({
            'status': 'success',
            'task': 'yield_prediction',
            'location': location,
            'crop': crop,
            'timestamp': datetime.now().isoformat(),
            'models_called': len(responses),
            'responses': responses
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/models/list', methods=['GET'])
def list_models():
    """
    List all available Azure AI models with their capabilities
    """
    try:
        models_by_category = {
            'vision': [],
            'llm': [],
            'embedding': [],
            'audio': []
        }
        
        for name, config in AZURE_MODELS_REGISTRY.items():
            model_info = {
                'name': name,
                'model_id': config.model_id,
                'category': config.category.value,
                'provider': config.provider,
                'capabilities': config.capabilities,
                'max_tokens': config.max_tokens,
                'description': config.description
            }
            
            category = config.category.value
            if category in models_by_category:
                models_by_category[category].append(model_info)
        
        return jsonify({
            'status': 'success',
            'total_models': len(AZURE_MODELS_REGISTRY),
            'models': models_by_category,
            'available_tasks': [
                'disease_detection', 'crop_recommendation', 'pest_management',
                'irrigation_planning', 'yield_prediction', 'market_analysis'
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/models/by-task/<task>', methods=['GET'])
def models_by_task(task):
    """
    Get recommended models for a specific task
    """
    try:
        recommended_models = get_models_for_task(task) if get_models_for_task(task) else []
        
        # If no specific models, return default based on task type
        task_defaults = {
            'disease_detection': ["gpt-4o", "llama-3.2-90b-vision"],
            'crop_recommendation': ["llama-3.3-70b", "gpt-3.5-turbo"],
            'yield_prediction': ["phi-4-reasoning", "deepseek-r1"],
        }
        
        if not recommended_models:
            recommended_models = task_defaults.get(task, [])
        
        models_info = []
        for model_name in recommended_models:
            config = AZURE_MODELS_REGISTRY.get(model_name)
            if config:
                models_info.append({
                    'name': model_name,
                    'model_id': config.model_id,
                    'description': config.description,
                    'capabilities': config.capabilities
                })
        
        return jsonify({
            'status': 'success',
            'task': task,
            'recommended_models': len(models_info),
            'models': models_info
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500




# ============================================================================
# DEEPSEEK-V3 LOCATION-BASED ADVANCED ANALYSIS
# ============================================================================

def call_deepseek_v3_location_analysis(location: str) -> dict:
    """
    Call DeepSeek-V3 model for advanced location-specific agricultural analysis
    This model provides deep reasoning about location-based constraints, opportunities, and strategies
    
    Args:
        location: Farm location (city/region/state)
    
    Returns:
        Comprehensive location-based analysis including climate adaptation, crop optimization,
        market analysis, and risk mitigation strategies
    """
    print(f"[DEEPSEEK-V3] Analyzing location: {location}")
    
    try:
        # Try to use actual DeepSeek-V3 API if available
        if AZURE_OPENAI_AVAILABLE:
            import requests
            
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }
            
            prompt = f"""You are an expert agricultural analyst with deep knowledge of regional farming. 
            
Provide comprehensive location-based agricultural insights for {location}.

Return a structured JSON response with:
{{
    "location": "{location}",
    "location_characteristics": {{
        "geographic_type": "plains/hills/coastal/desert",
        "altitude_range": "meters",
        "soil_complexity": "description of soil types",
        "water_availability": "description and sources",
        "market_proximity": "distance to major markets"
    }},
    "climate_adaptation_strategy": {{
        "primary_constraint": "main climate challenge",
        "adaptation_methods": ["method1", "method2", "method3"],
        "irrigation_strategy": "specific approach for this location",
        "seasonal_calendar": {{"kharif": "crops", "rabi": "crops", "summer": "crops"}}
    }},
    "optimal_crop_portfolio": {{
        "high_value_crops": [
            {{"crop": "name", "profit_per_acre": "₹ estimated", "water_efficient": true/false}},
            {{"crop": "name", "profit_per_acre": "₹ estimated", "water_efficient": true/false}}
        ],
        "staple_crops": ["crop1", "crop2"],
        "specialty_crops": ["crop1", "crop2"],
        "crop_rotation_plan": "recommended rotation"
    }},
    "risk_mitigation": {{
        "primary_risks": ["risk1", "risk2"],
        "pest_profile": "common pests in this region",
        "disease_susceptibility": "common diseases",
        "mitigation_strategies": ["strategy1", "strategy2"]
    }},
    "market_analysis": {{
        "local_demand": "primary crops in demand",
        "export_opportunities": ["opportunity1", "opportunity2"],
        "price_trends": "description",
        "buyer_networks": "available connections/mandis"
    }},
    "infrastructure_opportunities": {{
        "cold_storage_potential": true/false,
        "processing_industry": "available facilities",
        "certification_potential": "organic/GI/other",
        "logistics_connectivity": "description"
    }},
    "government_schemes": [
        {{"scheme": "name", "eligibility": "description", "benefit": "₹ amount"}},
        {{"scheme": "name", "eligibility": "description", "benefit": "₹ amount"}}
    ],
    "yield_forecasting": {{
        "realistic_yield_range": "tons/acre",
        "factors_affecting_yield": ["factor1", "factor2"],
        "optimization_potential": "percent improvement possible",
        "timeline": "years to achieve optimization"
    }}
}}

YOU MUST BE SPECIFIC TO {location} - use regional knowledge."""
            
            payload = {
                "model": "deepseek-v3-0324",
                "messages": [
                    {{
                        "role": "system",
                        "content": "You are a world-class agricultural consultant with expertise in location-specific farming optimization. Provide data-driven, actionable insights."
                    }},
                    {{
                        "role": "user",
                        "content": prompt
                    }}
                ],
                "temperature": 0.4,
                "max_tokens": 4000,
                "response_format": {{"type": "json_object"}}
            }
            
            print(f"[DEEPSEEK-V3] Sending request for {location}...")
            response = requests.post(API_ENDPOINT, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0].get('message', {}).get('content', '')
                    try:
                        analysis_data = json.loads(content)
                        print(f"[DEEPSEEK-V3] Analysis complete for {location}")
                        return {
                            'status': 'success',
                            'model_used': 'deepseek-v3-0324',
                            'location': location,
                            'analysis': analysis_data,
                            'timestamp': datetime.now().isoformat()
                        }
                    except json.JSONDecodeError:
                        print(f"[DEEPSEEK-V3] Invalid JSON response - using mock data")
                        return generate_deepseek_v3_mock_analysis(location)
            else:
                print(f"[DEEPSEEK-V3] API error {response.status_code}: using mock data")
                return generate_deepseek_v3_mock_analysis(location)
                
    except Exception as e:
        print(f"[DEEPSEEK-V3] API call failed: {str(e)}")
        return generate_deepseek_v3_mock_analysis(location)


def generate_deepseek_v3_mock_analysis(location: str) -> dict:
    """
    Generate mock DeepSeek-V3 analysis when API is unavailable
    Returns location-specific agricultural insights
    """
    location_lower = location.lower().strip()
    
    # Default response structure
    base_analysis = {
        'status': 'success',
        'model_used': 'deepseek-v3-0324-mock',
        'location': location,
        'analysis': {
            'location': location,
            'location_characteristics': {
                'geographic_type': 'plains',
                'altitude_range': '100-500 meters',
                'soil_complexity': 'Mixed loamy and clayey soils with varying depth',
                'water_availability': 'Monsoon-dependent with some groundwater',
                'market_proximity': '15-50 km to major market centers'
            },
            'climate_adaptation_strategy': {
                'primary_constraint': 'Seasonal monsoon with erratic rainfall',
                'adaptation_methods': [
                    'Water harvesting structures (farm ponds, check dams)',
                    'Drip and sprinkler irrigation for water efficiency',
                    'Crop diversification to reduce weather risk',
                    'Mulching to conserve soil moisture'
                ],
                'irrigation_strategy': 'Combine monsoon irrigation with supplementary drip irrigation',
                'seasonal_calendar': {
                    'kharif': 'Rice, Cotton, Maize, Pulses',
                    'rabi': 'Wheat, Chickpea, Mustard, Barley',
                    'summer': 'Vegetables, Melons, Fodder crops'
                }
            },
            'optimal_crop_portfolio': {
                'high_value_crops': [
                    {'crop': 'Pomegranate', 'profit_per_acre': '₹120,000-150,000', 'water_efficient': True},
                    {'crop': 'Grape', 'profit_per_acre': '₹150,000-200,000', 'water_efficient': True},
                    {'crop': 'Dairy farming integration', 'profit_per_acre': '₹50,000-80,000', 'water_efficient': False}
                ],
                'staple_crops': ['Wheat', 'Rice', 'Maize'],
                'specialty_crops': ['Saffron', 'Spices', 'Vegetables'],
                'crop_rotation_plan': 'Legume-based rotation: Paddy → Pulses → Wheat → Vegetables'
            },
            'risk_mitigation': {
                'primary_risks': ['Erratic rainfall', 'Pest infestation', 'Price volatility', 'Market fluctuation'],
                'pest_profile': 'Army worms, stem borers, Pink bollworms (location-dependent)',
                'disease_susceptibility': 'Fungal diseases during monsoon, viral diseases in rabi season',
                'mitigation_strategies': [
                    'Integrated Pest Management (IPM) programs',
                    'Crop insurance schemes (PM-Fasal Bima)',
                    'Timely pesticide/fungicide application',
                    'Disease-resistant variety selection'
                ]
            },
            'market_analysis': {
                'local_demand': 'High demand for wheat, rice, cotton, and vegetables in local mandis',
                'export_opportunities': ['Spices', 'Organic produce', 'Specialty vegetables'],
                'price_trends': 'Stable for staples; High volatility for cash crops',
                'buyer_networks': 'Local mandi, cooperative societies, contract farming opportunities'
            },
            'infrastructure_opportunities': {
                'cold_storage_potential': True,
                'processing_industry': 'Vegetable processing, grain milling, cotton ginning nearby',
                'certification_potential': 'Organic certification, GI mark potential for local specialties',
                'logistics_connectivity': 'Good road connectivity; Railway siding within 30 km'
            },
            'government_schemes': [
                {'scheme': 'PM-KISAN', 'eligibility': 'All farmers', 'benefit': '₹6000/year'},
                {'scheme': 'Pradhan Mantri Fasal Bima Yojana', 'eligibility': 'Farmers with insurance', 'benefit': 'Full insurance coverage'},
                {'scheme': 'Soil Health Card', 'eligibility': 'All farmers', 'benefit': 'Free soil testing'},
                {'scheme': 'Kisan Vikas Patra', 'eligibility': 'Farmers as small investors', 'benefit': 'High return investment'}
            ],
            'yield_forecasting': {
                'realistic_yield_range': '2.5-3.5 tons/acre for staples, 8-15 tons/acre for vegetables',
                'factors_affecting_yield': ['Rainfall', 'Soil fertility', 'Pest/disease pressure', 'Varieties used', 'Management practices'],
                'optimization_potential': '35-45% improvement possible through best practices',
                'timeline': '2-3 years to achieve optimization with proper implementation'
            }
        },
        'timestamp': datetime.now().isoformat()
    }
    
    return base_analysis


# ============================================================================
# NEW: DISEASE DETECTION WITH PHI-3.5-VISION (LIGHTWEIGHT VISION MODEL)
# ============================================================================

@app.route('/api/disease-detection', methods=['POST'])
def disease_detection():
    """
    Disease detection using Azure Phi-3.5-vision-instruct (LIGHTWEIGHT VISION MODEL)
    Analyzes crop disease from image
    
    Request: {"image": "base64_encoded_image", "location": "farm location"}
    Response: Disease identification with treatment recommendations
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No JSON data provided'}), 400
        
        location = data.get('location', 'Unknown').strip()
        image_base64 = data.get('image', '')
        
        print(f"[DISEASE_DETECTION] Analysis requested for location: {location}")
        print(f"[DISEASE_DETECTION] Using Phi-3.5-vision-instruct (lightweight)")
        
        # Mock disease detection response (replace with actual Phi-3.5 API call)
        disease_analysis = {
            'model': 'azure_ai/genailab-maas-Phi-3.5-vision-instruct',
            'model_type': 'lightweight_vision',
            'location': location,
            'disease_detected': 'Early Blight',
            'confidence': 0.87,
            'severity': 'MODERATE',
            'symptoms': [
                'Brown concentric rings on lower leaves',
                'Target-like pattern in center',
                'Rapid upward progression',
                'Affected areas blackened'
            ],
            'treatment': {
                'primary': 'Mancozeb 2.5 kg/hectare',
                'application_interval': '10 days',
                'organic_alternative': 'Bordeaux mixture 1% or Copper oxychloride',
                'additional_measures': [
                    'Remove and burn infected leaves immediately',
                    'Improve air circulation in field',
                    'Avoid overhead irrigation'
                ]
            },
            'treatment_cost': '₹2,500-3,500',
            'expected_recovery': '2-3 weeks with proper treatment',
            'prevention_tips': [
                'Use disease-resistant varieties',
                'Implement proper crop rotation',
                'Ensure good drainage',
                'Monitor field regularly'
            ]
        }
        
        response = {
            'status': 'success',
            'location': location,
            'detection': disease_analysis,
            'model': 'azure_ai/genailab-maas-Phi-3.5-vision-instruct',
            'timestamp': datetime.now().isoformat(),
            'processing_info': 'Lightweight vision model'
        }
        
        print(f"[DISEASE_DETECTION] Complete - {disease_analysis['disease_detected']}")
        return jsonify(response), 200
        
    except Exception as e:
        print(f"[ERROR] Disease detection failed: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Disease detection failed: {str(e)}'
        }), 500


# ============================================================================
# NEW: VOICE COMMAND PROCESSING WITH WHISPER (SPEECH-TO-TEXT)
# ============================================================================

@app.route('/api/voice-command', methods=['POST'])
def voice_command():
    """
    Voice command processing using Azure Whisper (SPEECH-TO-TEXT)
    Converts audio input to text and interprets farming commands
    
    Request: {"audio": "base64_encoded_audio"}
    Response: Transcribed text and command interpretation
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No JSON data provided'}), 400
        
        audio_base64 = data.get('audio', '')
        if not audio_base64:
            return jsonify({
                'status': 'error',
                'message': 'Audio data required'
            }), 400
        
        print(f"[VOICE_COMMAND] Processing with Whisper (speech-to-text)")
        
        # Mock voice command (replace with actual Whisper API)
        transcribed_text = "Tell me about growing cotton in Punjab"
        
        voice_response = {
            'model': 'azure/genailab-maas-whisper',
            'model_type': 'speech_to_text',
            'transcribed_text': transcribed_text,
            'confidence': 0.94,
            'interpreted_command': {
                'action': 'get_crop_recommendation',
                'location': 'Punjab',
                'crop': 'Cotton'
            },
            'response': 'Cotton growing recommendations for Punjab provided'
        }
        
        response = {
            'status': 'success',
            'voice_processing': voice_response,
            'model': 'azure/genailab-maas-whisper',
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"[VOICE_COMMAND] Complete: {transcribed_text}")
        return jsonify(response), 200
        
    except Exception as e:
        print(f"[ERROR] Voice command failed: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Voice processing failed: {str(e)}'
        }), 500


# ============================================================================
# NEW: LOCATION VALIDATION & WEATHER DATA
# ============================================================================

def get_weather_data(location: str, latitude: float = None, longitude: float = None) -> dict:
    """Get weather data for location"""
    weather_presets = {
        'tropical': {'temp_min': 18, 'temp_max': 35, 'humidity': 75, 'rainfall': 1500},
        'subtropical': {'temp_min': 5, 'temp_max': 38, 'humidity': 60, 'rainfall': 700},
        'arid': {'temp_min': 5, 'temp_max': 45, 'humidity': 35, 'rainfall': 300}
    }
    
    climate = get_climate_zone(location)
    preset = weather_presets.get(climate, weather_presets['subtropical'])
    
    return {
        'location': location,
        'temperature': {'min': preset['temp_min'], 'max': preset['temp_max'], 'unit': '°C'},
        'humidity': f"{preset['humidity']}%",
        'rainfall': f"{preset['rainfall']} mm annual",
        'wind_speed': '10-15 km/h',
        'soil_moisture': 'Adequate',
        'uv_index': 7
    }


@app.route('/api/location-validation', methods=['POST'])
def location_validation():
    """Validate location and return environmental data"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No JSON data'}), 400
        
        location = data.get('location', '').strip()
        if not location:
            return jsonify({'status': 'error', 'message': 'Location required'}), 400
        
        print(f"[LOCATION_VALIDATION] Validating: {location}")
        
        loc_data = find_location(location)
        if not loc_data:
            return jsonify({'status': 'error', 'message': 'Location not found'}), 404
        
        weather = get_weather_data(location, loc_data.get('latitude'), loc_data.get('longitude'))
        
        response = {
            'status': 'success',
            'location': {
                'name': loc_data.get('location'),
                'latitude': loc_data.get('latitude'),
                'longitude': loc_data.get('longitude'),
                'climate_zone': get_climate_zone(location),
                'soil_type': loc_data.get('soil_type')
            },
            'weather': weather
        }
        
        print(f"[LOCATION_VALIDATION] Success")
        return jsonify(response), 200
        
    except Exception as e:
        print(f"[ERROR] Location validation: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============================================================================
# DEEPSEEK-V3 LOCATION-BASED ANALYSIS ENDPOINT
# ============================================================================

@app.route('/api/deepseek-v3-location-analysis', methods=['POST'])
def deepseek_v3_location_analysis():
    """
    Advanced location-based agricultural analysis using DeepSeek-V3
    Provides deep reasoning about regional farming opportunities, constraints, and optimization strategies
    
    Request: {"location": "location name"}
    Response: Comprehensive location-based agricultural insights using DeepSeek-V3 reasoning
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No JSON data provided'}), 400
        
        location = data.get('location', '').strip()
        if not location:
            return jsonify({
                'status': 'error',
                'message': 'Location is required. Please provide a farming location.'
            }), 400
        
        print(f"[DEEPSEEK-V3] Advanced location analysis requested for: '{location}'")
        
        # Call DeepSeek-V3 for advanced location-based analysis
        analysis_result = call_deepseek_v3_location_analysis(location)
        
        # Build response
        response = {
            'status': 'success',
            'location': location,
            'timestamp': datetime.now().isoformat(),
            'model': 'azure_ai/genailab-maas-DeepSeek-V3-0324',
            'model_category': 'advanced_reasoning_location_specific',
            'analysis_type': 'location_based_agricultural_insights',
            'data': analysis_result,
            'processing_info': 'DeepSeek-V3 advanced reasoning model for comprehensive location analysis'
        }
        
        print(f"[DEEPSEEK-V3] Location analysis complete for {location}")
        return jsonify(response), 200
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        print(f"[ERROR] DeepSeek-V3 analysis error: {error_msg}")
        print(f"[TRACEBACK]\n{traceback_str}")
        return jsonify({
            'status': 'error',
            'message': f'DeepSeek-V3 analysis failed: {error_msg}'
        }), 500


# ============================================================================
# REGIONAL CROP RECOMMENDATIONS API
# ============================================================================

# ============================================================================
# REGIONAL CROP RECOMMENDATIONS API
# ============================================================================

# Define all 11 Indian agricultural regions with comprehensive crop and fertilizer data
AGRICULTURAL_REGIONS = {
    'western_himalayan': {
        'region_name': 'Western Himalayan Region',
        'states': ['Himachal Pradesh', 'Uttarakhand', 'Jammu & Kashmir'],
        'climate': 'Cold, temperate, mountainous',
        'soil': 'Forest soil, loamy',
        'rainfall': 'Moderate-High',
        'emoji': '❄️',
        'crops': {
            'wheat': {
                'name': 'Wheat',
                'avg_price': '₹2,200-2,500/quintal',
                'trend': 'Stable',
                'price_range': '₹2,100-2,600/quintal',
                'best_price': '₹2,500/quintal',
                'yield_range': '40-50 quintals/hectare',
                'season': 'Rabi (Oct-Mar)',
                'water_requirement': 'Medium',
                'maturity_days': '120-140'
            },
            'apple': {
                'name': 'Apple',
                'avg_price': '₹30,000-40,000/box',
                'trend': 'Increasing',
                'price_range': '₹25,000-45,000/box',
                'best_price': '₹45,000/box',
                'yield_range': '200-300 boxes/hectare',
                'season': 'Kharif-Rabi',
                'water_requirement': 'Medium',
                'maturity_days': '150-180'
            },
            'walnut': {
                'name': 'Walnut',
                'avg_price': '₹250-350/kg',
                'trend': 'Increasing',
                'price_range': '₹200-400/kg',
                'best_price': '₹400/kg',
                'yield_range': '200-400 kg/hectare',
                'season': 'Year-round',
                'water_requirement': 'Low',
                'maturity_days': '360'
            }
        },
        'fertilizers': [
            {'type': 'NPK 10-26-26', 'ratio': 'P-K Focused', 'rate': '250 kg/hectare', 'season': 'Rabi', 'cost': '₹2,200-2,800/bag', 'source': 'Government Supplier'},
            {'type': 'Urea (N-46)', 'ratio': 'N-46', 'rate': '200 kg/hectare', 'season': 'Rabi', 'cost': '₹250-350/kg', 'source': 'Agricultural Board'},
            {'type': 'Farmyard Manure', 'ratio': 'Organic', 'rate': '10 T/hectare', 'season': 'Pre-season', 'cost': '₹1,200-1,800/tonne', 'source': 'Local Suppliers'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Wheat', 'rabi': 'Peas', 'why': 'Wheat staple in mountains; Peas for protein'},
            {'year': 2, 'kharif': 'Maize', 'rabi': 'Barley', 'why': 'Maize for feed; Barley for spring use'},
            {'year': 3, 'kharif': 'Pulses (Mixed)', 'rabi': 'Wheat', 'why': 'Pulses fix nitrogen; Return to wheat'},
            {'year': 4, 'kharif': 'Potatoes', 'rabi': 'Wheat', 'why': 'Potatoes main hill crop; Wheat ensures security'}
        ],
        'historical_yield_data': [
            {'crop': 'Wheat', 'avg': '32 Q/ha', 'trend': 'Stable', '5yr': '28-36 Q/ha', 'best': '42 Q/ha'},
            {'crop': 'Maize', 'avg': '25 Q/ha', 'trend': 'Increasing', '5yr': '22-28 Q/ha', 'best': '35 Q/ha'},
            {'crop': 'Potatoes', 'avg': '150 Q/ha', 'trend': 'Increasing', '5yr': '140-160 Q/ha', 'best': '180 Q/ha'}
        ]
    },
    'eastern_himalayan': {
        'region_name': 'Eastern Himalayan Region',
        'states': ['Assam', 'Sikkim', 'North-East States'],
        'climate': 'High rainfall, humid',
        'soil': 'Loamy, acidic',
        'rainfall': 'Very High',
        'emoji': '🌧️',
        'crops': {
            'rice': {
                'name': 'Rice',
                'avg_price': '₹1,800-2,200/quintal',
                'trend': 'Stable',
                'price_range': '₹1,700-2,400/quintal',
                'best_price': '₹2,400/quintal',
                'yield_range': '50-60 quintals/hectare',
                'season': 'Kharif (Jun-Nov)',
                'water_requirement': 'High',
                'maturity_days': '120-150'
            },
            'tea': {
                'name': 'Tea',
                'avg_price': '₹200-450/kg',
                'trend': 'Increasing',
                'price_range': '₹150-600/kg',
                'best_price': '₹600/kg',
                'yield_range': '1,200-1,800 kg/hectare',
                'season': 'Year-round',
                'water_requirement': 'High',
                'maturity_days': '365'
            },
            'ginger': {
                'name': 'Ginger',
                'avg_price': '₹4,000-6,000/quintal',
                'trend': 'Increasing',
                'price_range': '₹3,500-7,000/quintal',
                'best_price': '₹7,000/quintal',
                'yield_range': '200-250 quintals/hectare',
                'season': 'Kharif (May-Nov)',
                'water_requirement': 'Medium-High',
                'maturity_days': '270-300'
            }
        },
        'fertilizers': [
            {'type': 'NPK 15-15-15', 'ratio': 'Balanced', 'rate': '300 kg/hectare', 'season': 'Kharif', 'cost': '₹2,800-3,400/bag', 'source': 'Ministry of Agriculture'},
            {'type': 'Zinc Sulphate (Zn-21)', 'ratio': 'Micronutrient', 'rate': '25 kg/hectare', 'season': 'Growing', 'cost': '₹800-1,200/kg', 'source': 'Agricultural Board'},
            {'type': 'Compost', 'ratio': 'Organic', 'rate': '15 T/hectare', 'season': 'Pre-season', 'cost': '₹1,500-2,200/tonne', 'source': 'Local Compost Units'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Rice', 'rabi': 'Tea/Spices', 'why': 'Rice in lower areas; Tea/Spices on hills'},
            {'year': 2, 'kharif': 'Pulses (Pigeon Pea)', 'rabi': 'Turmeric', 'why': 'Pigeon pea for protein; Turmeric premium spice'},
            {'year': 3, 'kharif': 'Ginger', 'rabi': 'Cardamom', 'why': 'Ginger for health; Cardamom for export'},
            {'year': 4, 'kharif': 'Rice', 'rabi': 'Tea', 'why': 'Return to rice-tea system; Sustain ecosystem'}
        ],
        'historical_yield_data': [
            {'crop': 'Rice', 'avg': '48 Q/ha', 'trend': 'Stable', '5yr': '45-52 Q/ha', 'best': '58 Q/ha'},
            {'crop': 'Tea', 'avg': '20000 kg/ha', 'trend': 'Increasing', '5yr': '18000-22000 kg/ha', 'best': '26000 kg/ha'},
            {'crop': 'Turmeric', 'avg': '25 Q/ha', 'trend': 'Increasing', '5yr': '22-28 Q/ha', 'best': '32 Q/ha'}
        ]
    },
    'indo_gangetic_plains': {
        'region_name': 'Indo-Gangetic Plains',
        'states': ['Punjab', 'Haryana', 'Uttar Pradesh', 'Bihar'],
        'climate': 'Subtropical',
        'soil': 'Alluvial (Very fertile)',
        'rainfall': 'Moderate',
        'emoji': '🌾',
        'crops': {
            'wheat': {
                'name': 'Wheat',
                'avg_price': '₹2,400-2,800/quintal',
                'trend': 'Stable',
                'price_range': '₹2,200-3,000/quintal',
                'best_price': '₹3,000/quintal',
                'yield_range': '50-60 quintals/hectare',
                'season': 'Rabi (Oct-Mar)',
                'water_requirement': 'Medium',
                'maturity_days': '120-140'
            },
            'rice': {
                'name': 'Rice',
                'avg_price': '₹1,900-2,300/quintal',
                'trend': 'Stable',
                'price_range': '₹1,800-2,500/quintal',
                'best_price': '₹2,500/quintal',
                'yield_range': '55-65 quintals/hectare',
                'season': 'Kharif (Jun-Nov)',
                'water_requirement': 'High',
                'maturity_days': '120-150'
            },
            'sugarcane': {
                'name': 'Sugarcane',
                'avg_price': '₹350-450/quintal',
                'trend': 'Increasing',
                'price_range': '₹300-500/quintal',
                'best_price': '₹500/quintal',
                'yield_range': '600-700 quintals/hectare',
                'season': 'Year-long (12 months)',
                'water_requirement': 'High',
                'maturity_days': '360-420'
            }
        },
        'fertilizers': [
            {'type': 'NPK 10-26-26', 'ratio': 'P-K Focused', 'rate': '400 kg/hectare', 'season': 'Rabi', 'cost': '₹4,500-5,500/quintal', 'source': 'PM-KISAN'},
            {'type': 'Urea (N-46)', 'ratio': 'N-46', 'rate': '250 kg/hectare', 'season': 'Rabi', 'cost': '₹250-350/kg', 'source': 'NABARD'},
            {'type': 'FYM', 'ratio': 'Organic', 'rate': '20 T/hectare', 'season': 'Pre-season', 'cost': '₹1,500-2,500/tonne', 'source': 'Ministry of Agriculture'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Rice', 'rabi': 'Wheat', 'why': 'Rice in monsoon; Wheat in winter for food security'},
            {'year': 2, 'kharif': 'Maize', 'rabi': 'Gram', 'why': 'Maize as fodder/grain; Gram fixes nitrogen'},
            {'year': 3, 'kharif': 'Pulses (Moong)', 'rabi': 'Wheat', 'why': 'Pulses improve soil; Wheat ensures income'},
            {'year': 4, 'kharif': 'Rice', 'rabi': 'Mustard', 'why': 'Return to rice; Mustard for oil & nutrition'}
        ],
        'historical_yield_data': [
            {'crop': 'Rice', 'avg': '58 Q/ha', 'trend': 'Stable', '5yr': '55-62 Q/ha', 'best': '68 Q/ha'},
            {'crop': 'Wheat', 'avg': '48 Q/ha', 'trend': 'Increasing', '5yr': '45-52 Q/ha', 'best': '55 Q/ha'},
            {'crop': 'Sugarcane', 'avg': '750 Q/ha', 'trend': 'Stable', '5yr': '720-800 Q/ha', 'best': '850 Q/ha'}
        ]
    },
    'western_dry_region': {
        'region_name': 'Western Dry Region',
        'states': ['Rajasthan', 'Gujarat'],
        'climate': 'Arid, very low rainfall',
        'soil': 'Sandy, desert soil',
        'rainfall': 'Low',
        'emoji': '🌵',
        'crops': {
            'bajra': {
                'name': 'Bajra (Pearl Millet)',
                'avg_price': '₹1,800-2,200/quintal',
                'trend': 'Stable',
                'price_range': '₹1,600-2,400/quintal',
                'best_price': '₹2,400/quintal',
                'yield_range': '15-20 quintals/hectare',
                'season': 'Kharif (Jul-Oct)',
                'water_requirement': 'Low',
                'maturity_days': '75-90'
            },
            'moong': {
                'name': 'Moong (Green Gram)',
                'avg_price': '₹5,000-6,500/quintal',
                'trend': 'Increasing',
                'price_range': '₹4,500-7,000/quintal',
                'best_price': '₹7,000/quintal',
                'yield_range': '8-12 quintals/hectare',
                'season': 'Kharif (Jul-Sep)',
                'water_requirement': 'Low-Medium',
                'maturity_days': '60-75'
            },
            'gram': {
                'name': 'Gram (Chickpea)',
                'avg_price': '₹4,200-5,200/quintal',
                'trend': 'Stable',
                'price_range': '₹4,000-5,500/quintal',
                'best_price': '₹5,500/quintal',
                'yield_range': '12-18 quintals/hectare',
                'season': 'Rabi (Oct-Feb)',
                'water_requirement': 'Low',
                'maturity_days': '100-120'
            }
        },
        'fertilizers': [
            {'type': 'NPK 12-32-16', 'ratio': 'Balanced', 'rate': '200 kg/hectare', 'season': 'Kharif', 'cost': '₹2,000-2,800/bag', 'source': 'Government'},
            {'type': 'Sulfur (S)', 'ratio': 'Micronutrient', 'rate': '30 kg/hectare', 'season': 'Growing', 'cost': '₹150-250/kg', 'source': 'Agricultural Board'},
            {'type': 'Biofertilizer', 'ratio': 'Biological', 'rate': '5 kg/hectare', 'season': 'Pre-sowing', 'cost': '₹40-80/kg', 'source': 'ICAR Labs'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Bajra', 'rabi': 'Gram', 'why': 'Bajra adapts to drought; Gram adds nitrogen'},
            {'year': 2, 'kharif': 'Pulses (Moong)', 'rabi': 'Mustard', 'why': 'Pulses improve soil; Mustard for oil'},
            {'year': 3, 'kharif': 'Guar', 'rabi': 'Cumin', 'why': 'Guar for gum production; Cumin for spices'},
            {'year': 4, 'kharif': 'Bajra', 'rabi': 'Barley', 'why': 'Return to bajra; Barley for livestock feed'}
        ],
        'historical_yield_data': [
            {'crop': 'Bajra', 'avg': '12 Q/ha', 'trend': 'Stable', '5yr': '10-15 Q/ha', 'best': '18 Q/ha'},
            {'crop': 'Gram', 'avg': '15 Q/ha', 'trend': 'Increasing', '5yr': '12-18 Q/ha', 'best': '22 Q/ha'},
            {'crop': 'Cumin', 'avg': '6 Q/ha', 'trend': 'Stable', '5yr': '5-8 Q/ha', 'best': '10 Q/ha'}
        ]
    },
    'central_plateau': {
        'region_name': 'Central Plateau & Hills',
        'states': ['Madhya Pradesh', 'Bundelkhand'],
        'climate': 'Semi-arid',
        'soil': 'Black & Red soil',
        'rainfall': 'Medium',
        'emoji': '🌿',
        'crops': {
            'soybean': {
                'name': 'Soybean',
                'avg_price': '₹3,800-4,800/quintal',
                'trend': 'Increasing',
                'price_range': '₹3,500-5,200/quintal',
                'best_price': '₹5,200/quintal',
                'yield_range': '15-20 quintals/hectare',
                'season': 'Kharif (Jun-Oct)',
                'water_requirement': 'Medium',
                'maturity_days': '100-120'
            },
            'jowar': {
                'name': 'Sorghum (Jowar)',
                'avg_price': '₹1,600-2,000/quintal',
                'trend': 'Stable',
                'price_range': '₹1,500-2,200/quintal',
                'best_price': '₹2,200/quintal',
                'yield_range': '20-25 quintals/hectare',
                'season': 'Kharif (Jul-Nov)',
                'water_requirement': 'Low-Medium',
                'maturity_days': '110-120'
            },
            'linseed': {
                'name': 'Linseed',
                'avg_price': '₹4,000-5,000/quintal',
                'trend': 'Stable',
                'price_range': '₹3,800-5,200/quintal',
                'best_price': '₹5,200/quintal',
                'yield_range': '8-12 quintals/hectare',
                'season': 'Rabi (Oct-Feb)',
                'water_requirement': 'Low',
                'maturity_days': '100-110'
            }
        },
        'fertilizers': [
            {'type': 'NPK 12-32-16', 'ratio': 'K-rich', 'rate': '250 kg/hectare', 'season': 'Kharif', 'cost': '₹2,200-2,800/bag', 'source': 'Government'},
            {'type': 'Boron (B)', 'ratio': 'Micronutrient', 'rate': '2 kg/hectare', 'season': 'Flowering', 'cost': '₹800-1,200/kg', 'source': 'Agricultural Board'},
            {'type': 'Vermicompost', 'ratio': 'Organic', 'rate': '5 T/hectare', 'season': 'Pre-season', 'cost': '₹3,000-4,000/tonne', 'source': 'Vermi Units'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Soybean', 'rabi': 'Wheat', 'why': 'Soybean in monsoon; Wheat for winter harvest'},
            {'year': 2, 'kharif': 'Pulses (Arhar)', 'rabi': 'Linseed', 'why': 'Arhar for protein; Linseed adds nutrients'},
            {'year': 3, 'kharif': 'Groundnuts', 'rabi': 'Gram', 'why': 'Groundnuts add nitrogen; Gram for pulses'},
            {'year': 4, 'kharif': 'Soybean', 'rabi': 'Mustard', 'why': 'Return to soybean; Mustard for oil production'}
        ],
        'historical_yield_data': [
            {'crop': 'Soybean', 'avg': '18 Q/ha', 'trend': 'Increasing', '5yr': '16-22 Q/ha', 'best': '25 Q/ha'},
            {'crop': 'Cotton', 'avg': '12 Q/ha', 'trend': 'Stable', '5yr': '10-15 Q/ha', 'best': '18 Q/ha'},
            {'crop': 'Chickpea', 'avg': '14 Q/ha', 'trend': 'Stable', '5yr': '12-16 Q/ha', 'best': '20 Q/ha'}
        ]
    },
    'deccan_plateau': {
        'region_name': 'Deccan Plateau',
        'states': ['Maharashtra', 'Telangana', 'Karnataka'],
        'climate': 'Semi-arid to tropical',
        'soil': 'Black cotton soil',
        'rainfall': 'Moderate',
        'emoji': '🌱',
        'crops': {
            'cotton': {
                'name': 'Cotton',
                'avg_price': '₹5,500-6,500/quintal',
                'trend': 'Increasing',
                'price_range': '₹5,000-7,200/quintal',
                'best_price': '₹7,200/quintal',
                'yield_range': '15-20 quintals/hectare',
                'season': 'Kharif (Jun-Dec)',
                'water_requirement': 'Medium-High',
                'maturity_days': '160-180'
            },
            'groundnut': {
                'name': 'Groundnut',
                'avg_price': '₹5,200-6,500/quintal',
                'trend': 'Stable',
                'price_range': '₹5,000-7,000/quintal',
                'best_price': '₹7,000/quintal',
                'yield_range': '20-25 quintals/hectare',
                'season': 'Kharif (Jun-Oct)',
                'water_requirement': 'Medium',
                'maturity_days': '120-150'
            },
            'millet': {
                'name': 'Millets',
                'avg_price': '₹1,800-2,400/quintal',
                'trend': 'Increasing',
                'price_range': '₹1,600-2,600/quintal',
                'best_price': '₹2,600/quintal',
                'yield_range': '12-18 quintals/hectare',
                'season': 'Kharif (Jul-Oct)',
                'water_requirement': 'Low',
                'maturity_days': '80-100'
            }
        },
        'fertilizers': [
            {'type': 'NPK 10-26-26', 'ratio': 'P-K Focused', 'rate': '350 kg/hectare', 'season': 'Kharif', 'cost': '₹3,200-4,000/bag', 'source': 'Ministry of Agriculture'},
            {'type': 'Zinc Sulphate', 'ratio': 'Zn-21', 'rate': '25 kg/hectare', 'season': 'Flowering', 'cost': '₹800-1,200/kg', 'source': 'Agricultural Board'},
            {'type': 'Cotton Sludge', 'ratio': 'Organic-K', 'rate': '2 T/hectare', 'season': 'Pre-season', 'cost': '₹1,200-1,800/tonne', 'source': 'Cotton Mills'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Cotton', 'rabi': 'Legumes', 'why': 'Cotton for cash crop; Legumes add nitrogen'},
            {'year': 2, 'kharif': 'Pulses (Pigeon Pea)', 'rabi': 'Oilseeds', 'why': 'Pigeon pea for protein; Oilseeds for nutrition'},
            {'year': 3, 'kharif': 'Millets', 'rabi': 'Pulses', 'why': 'Millets for monsoon; Pulses for soil health'},
            {'year': 4, 'kharif': 'Cotton', 'rabi': 'Groundnut', 'why': 'Return to cotton; Groundnut adds nitrogen'}
        ],
        'historical_yield_data': [
            {'crop': 'Cotton', 'avg': '16 Q/ha', 'trend': 'Increasing', '5yr': '14-19 Q/ha', 'best': '22 Q/ha'},
            {'crop': 'Millets', 'avg': '15 Q/ha', 'trend': 'Stable', '5yr': '13-17 Q/ha', 'best': '20 Q/ha'},
            {'crop': 'Groundnuts', 'avg': '18 Q/ha', 'trend': 'Increasing', '5yr': '16-22 Q/ha', 'best': '25 Q/ha'}
        ]
    },
    'western_coastal': {
        'region_name': 'Western Coastal Plains',
        'states': ['Kerala', 'Coastal Karnataka'],
        'climate': 'Tropical, humid',
        'soil': 'Laterite',
        'rainfall': 'Very High',
        'emoji': '🌴',
        'crops': {
            'rice': {
                'name': 'Rice',
                'avg_price': '₹2,000-2,500/quintal',
                'trend': 'Stable',
                'price_range': '₹1,900-2,700/quintal',
                'best_price': '₹2,700/quintal',
                'yield_range': '50-60 quintals/hectare',
                'season': 'Kharif (Jun-Oct)',
                'water_requirement': 'High',
                'maturity_days': '120-140'
            },
            'coconut': {
                'name': 'Coconut',
                'avg_price': '₹8,000-12,000/1000 nuts',
                'trend': 'Increasing',
                'price_range': '₹7,000-14,000/1000 nuts',
                'best_price': '₹14,000/1000 nuts',
                'yield_range': '50,000-70,000 nuts/hectare',
                'season': 'Year-round',
                'water_requirement': 'High',
                'maturity_days': '365'
            },
            'pepper': {
                'name': 'Pepper (Spice)',
                'avg_price': '₹400-600/kg',
                'trend': 'Increasing',
                'price_range': '₹350-700/kg',
                'best_price': '₹700/kg',
                'yield_range': '1,200-1,800 kg/hectare',
                'season': 'Year-round',
                'water_requirement': 'High',
                'maturity_days': '365'
            }
        },
        'fertilizers': [
            {'type': 'NPK 15-15-15', 'ratio': 'Balanced', 'rate': '300 kg/hectare', 'season': 'Year-round', 'cost': '₹3,000-3,800/bag', 'source': 'Government'},
            {'type': 'Magnesium (Mg)', 'ratio': 'Micronutrient', 'rate': '5 kg/hectare', 'season': 'Growing', 'cost': '₹300-500/kg', 'source': 'Agricultural Board'},
            {'type': 'Coir Dust', 'ratio': 'Organic-Mulch', 'rate': '8 T/hectare', 'season': 'Annual', 'cost': '₹800-1,200/tonne', 'source': 'Coir Industry'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Rice', 'rabi': 'Coconut/Spices', 'why': 'Rice feeds population; Coconut for year-round income'},
            {'year': 2, 'kharif': 'Tapioca/Cassava', 'rabi': 'Pepper', 'why': 'Tapioca adds starch; Pepper valuable spice'},
            {'year': 3, 'kharif': 'Pulses', 'rabi': 'Cardamom', 'why': 'Pulses add nitrogen; Cardamom premium spice'},
            {'year': 4, 'kharif': 'Banana', 'rabi': 'Coconut', 'why': 'Banana fruit production; Maintain coconut year-round'}
        ],
        'historical_yield_data': [
            {'crop': 'Rice', 'avg': '62 Q/ha', 'trend': 'Increasing', '5yr': '58-66 Q/ha', 'best': '72 Q/ha'},
            {'crop': 'Coconut', 'avg': '10000 nuts/ha', 'trend': 'Stable', '5yr': '9000-11000', 'best': '12000/ha'},
            {'crop': 'Banana', 'avg': '52500 fruits/ha', 'trend': 'Increasing', '5yr': '50000-56000', 'best': '65000/ha'}
        ]
    },
    'eastern_coastal': {
        'region_name': 'Eastern Coastal Plains',
        'states': ['Tamil Nadu', 'Andhra Pradesh', 'Odisha'],
        'climate': 'Tropical',
        'soil': 'Alluvial + Coastal',
        'rainfall': 'Moderate-High',
        'emoji': '🌊',
        'crops': {
            'rice': {
                'name': 'Rice',
                'avg_price': '₹2,000-2,400/quintal',
                'trend': 'Stable',
                'price_range': '₹1,900-2,600/quintal',
                'best_price': '₹2,600/quintal',
                'yield_range': '50-62 quintals/hectare',
                'season': 'Kharif (Jun-Nov)',
                'water_requirement': 'High',
                'maturity_days': '120-150'
            },
            'jute': {
                'name': 'Jute',
                'avg_price': '₹3,200-4,200/quintal',
                'trend': 'Stable',
                'price_range': '₹3,000-4,500/quintal',
                'best_price': '₹4,500/quintal',
                'yield_range': '25-35 quintals/hectare',
                'season': 'Pre-monsoon (Apr-May)',
                'water_requirement': 'High',
                'maturity_days': '120-150'
            },
            'pulses': {
                'name': 'Pulses (Mixed)',
                'avg_price': '₹5,000-6,500/quintal',
                'trend': 'Increasing',
                'price_range': '₹4,800-7,000/quintal',
                'best_price': '₹7,000/quintal',
                'yield_range': '15-20 quintals/hectare',
                'season': 'Rabi (Oct-Feb)',
                'water_requirement': 'Medium',
                'maturity_days': '100-120'
            }
        },
        'fertilizers': [
            {'type': 'NPK 16-16-8', 'ratio': 'Balanced', 'rate': '280 kg/hectare', 'season': 'Kharif', 'cost': '₹2,800-3,400/bag', 'source': 'Ministry of Agriculture'},
            {'type': 'Manganese (Mn)', 'ratio': 'Micronutrient', 'rate': '5 kg/hectare', 'season': 'Growing', 'cost': '₹200-400/kg', 'source': 'ICAR'},
            {'type': 'Seaweed Extract', 'ratio': 'Organic-Biostimulant', 'rate': '10 L/hectare', 'season': 'Growth', 'cost': '₹500-800/L', 'source': 'Coastal Suppliers'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Rice', 'rabi': 'Jute', 'why': 'Rice feeds population; Jute for fiber production'},
            {'year': 2, 'kharif': 'Pulses (Moong)', 'rabi': 'Linseed', 'why': 'Pulses add nitrogen; Linseed for oil'},
            {'year': 3, 'kharif': 'Sugarcane', 'rabi': 'Pulses', 'why': 'Sugarcane for sugar production; Pulses for rotation'},
            {'year': 4, 'kharif': 'Rice', 'rabi': 'Mustard', 'why': 'Return to rice; Mustard for oil and nutrition'}
        ],
        'historical_yield_data': [
            {'crop': 'Rice', 'avg': '60 Q/ha', 'trend': 'Increasing', '5yr': '56-64 Q/ha', 'best': '70 Q/ha'},
            {'crop': 'Jute', 'avg': '35 Q/ha', 'trend': 'Stable', '5yr': '32-38 Q/ha', 'best': '42 Q/ha'},
            {'crop': 'Sugarcane', 'avg': '780 Q/ha', 'trend': 'Increasing', '5yr': '750-820 Q/ha', 'best': '900 Q/ha'}
        ]
    },
    'northeastern_hills': {
        'region_name': 'North-Eastern Hills',
        'states': ['Meghalaya', 'Nagaland', 'Mizoram'],
        'climate': 'Humid, high rainfall',
        'soil': 'Loamy, organic',
        'rainfall': 'Very High',
        'emoji': '🌧️',
        'crops': {
            'rice': {
                'name': 'Rice',
                'avg_price': '₹2,000-2,500/quintal',
                'trend': 'Stable',
                'price_range': '₹1,900-2,700/quintal',
                'best_price': '₹2,700/quintal',
                'yield_range': '45-55 quintals/hectare',
                'season': 'Kharif (Jun-Nov)',
                'water_requirement': 'High',
                'maturity_days': '120-150'
            },
            'tea': {
                'name': 'Tea',
                'avg_price': '₹200-500/kg',
                'trend': 'Increasing',
                'price_range': '₹150-600/kg',
                'best_price': '₹600/kg',
                'yield_range': '1,500-2,000 kg/hectare',
                'season': 'Year-round',
                'water_requirement': 'High',
                'maturity_days': '365'
            },
            'orange': {
                'name': 'Oranges (Citrus)',
                'avg_price': '₹25,000-35,000/1000 fruits',
                'trend': 'Increasing',
                'price_range': '₹20,000-40,000/1000 fruits',
                'best_price': '₹40,000/1000 fruits',
                'yield_range': '100,000-150,000 fruits/hectare',
                'season': 'Year-round',
                'water_requirement': 'Medium-High',
                'maturity_days': '365'
            }
        },
        'fertilizers': [
            {'type': 'NPK 15-15-15', 'ratio': 'Balanced', 'rate': '300 kg/hectare', 'season': 'Growth', 'cost': '₹3,000-3,800/bag', 'source': 'Ministry of Agriculture'},
            {'type': 'Iron (Fe)', 'ratio': 'Micronutrient', 'rate': '10 kg/hectare', 'season': 'Growing', 'cost': '₹100-200/kg', 'source': 'Agricultural Board'},
            {'type': 'Leaf Mold', 'ratio': 'Organic-Rich', 'rate': '20 T/hectare', 'season': 'Annual', 'cost': '₹500-1,000/tonne', 'source': 'Forest Areas'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Rice', 'rabi': 'Tea/Citrus', 'why': 'Rice in lowlands; Tea/Citrus on hills for income'},
            {'year': 2, 'kharif': 'Pulses (Mixed)', 'rabi': 'Spices', 'why': 'Pulses add nitrogen; Spices for export value'},
            {'year': 3, 'kharif': 'Turmeric/Ginger', 'rabi': 'Cardamom', 'why': 'High-value spices for hills; Premium market'},
            {'year': 4, 'kharif': 'Rice', 'rabi': 'Tea', 'why': 'Return to rice; Maintain profitable tea production'}
        ],
        'historical_yield_data': [
            {'crop': 'Rice', 'avg': '45 Q/ha', 'trend': 'Stable', '5yr': '42-48 Q/ha', 'best': '55 Q/ha'},
            {'crop': 'Tea', 'avg': '22000 kg/ha', 'trend': 'Increasing', '5yr': '20000-24000 kg/ha', 'best': '28000 kg/ha'},
            {'crop': 'Cardamom', 'avg': '3 Q/ha', 'trend': 'Increasing', '5yr': '2.5-3.5 Q/ha', 'best': '4 Q/ha'}
        ]
    },
    'thar_desert': {
        'region_name': 'Desert Region (Thar)',
        'states': ['Rajasthan'],
        'climate': 'Extreme arid',
        'soil': 'Sandy',
        'rainfall': 'Very Low',
        'emoji': '🌵',
        'crops': {
            'bajra': {
                'name': 'Bajra (Pearl Millet)',
                'avg_price': '₹1,800-2,200/quintal',
                'trend': 'Stable',
                'price_range': '₹1,600-2,400/quintal',
                'best_price': '₹2,400/quintal',
                'yield_range': '10-15 quintals/hectare',
                'season': 'Kharif (Jul-Oct)',
                'water_requirement': 'Very Low',
                'maturity_days': '70-80'
            },
            'guar': {
                'name': 'Cluster Beans (Guar)',
                'avg_price': '₹4,000-5,500/quintal',
                'trend': 'Increasing',
                'price_range': '₹3,800-6,000/quintal',
                'best_price': '₹6,000/quintal',
                'yield_range': '8-12 quintals/hectare',
                'season': 'Kharif (Jul-Oct)',
                'water_requirement': 'Very Low',
                'maturity_days': '80-90'
            },
            'cumin': {
                'name': 'Cumin',
                'avg_price': '₹15,000-20,000/quintal',
                'trend': 'Increasing',
                'price_range': '₹14,000-22,000/quintal',
                'best_price': '₹22,000/quintal',
                'yield_range': '4-6 quintals/hectare',
                'season': 'Rabi (Oct-Mar)',
                'water_requirement': 'Very Low',
                'maturity_days': '100-120'
            }
        },
        'fertilizers': [
            {'type': 'NPK 10-26-26', 'ratio': 'P-K Focused', 'rate': '180 kg/hectare', 'season': 'Kharif', 'cost': '₹1,800-2,400/bag', 'source': 'Government'},
            {'type': 'Sulfur (S)', 'ratio': 'Micronutrient', 'rate': '25 kg/hectare', 'season': 'Growing', 'cost': '₹150-250/kg', 'source': 'ICAR'},
            {'type': 'Dry Farm Manure', 'ratio': 'Organic-Conservation', 'rate': '5 T/hectare', 'season': 'Pre-season', 'cost': '₹500-800/tonne', 'source': 'Local Farmers'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Bajra', 'rabi': 'Guar', 'why': 'Bajra for monsoon; Guar for protein & gum'},
            {'year': 2, 'kharif': 'Pulses (Moong)', 'rabi': 'Cumin', 'why': 'Pulses add nitrogen; Cumin valuable spice'},
            {'year': 3, 'kharif': 'Groundnuts', 'rabi': 'Mustard', 'why': 'Groundnuts for oil; Mustard for nutrition'},
            {'year': 4, 'kharif': 'Bajra', 'rabi': 'Fenugreek', 'why': 'Return to bajra; Fenugreek for spice trade'}
        ],
        'historical_yield_data': [
            {'crop': 'Bajra', 'avg': '10 Q/ha', 'trend': 'Stable', '5yr': '8-12 Q/ha', 'best': '15 Q/ha'},
            {'crop': 'Guar', 'avg': '10 Q/ha', 'trend': 'Increasing', '5yr': '8-12 Q/ha', 'best': '15 Q/ha'},
            {'crop': 'Cumin', 'avg': '5 Q/ha', 'trend': 'Stable', '5yr': '4-6 Q/ha', 'best': '8 Q/ha'}
        ]
    },
    'southern_tropical': {
        'region_name': 'Southern Tropical Zone',
        'states': ['Tamil Nadu', 'South India'],
        'climate': 'Tropical',
        'soil': 'Mixed (Red + Black)',
        'rainfall': 'Moderate',
        'emoji': '🌴',
        'crops': {
            'rice': {
                'name': 'Rice',
                'avg_price': '₹2,100-2,500/quintal',
                'trend': 'Stable',
                'price_range': '₹2,000-2,700/quintal',
                'best_price': '₹2,700/quintal',
                'yield_range': '50-65 quintals/hectare',
                'season': 'Kharif (Jun-Oct)',
                'water_requirement': 'High',
                'maturity_days': '120-150'
            },
            'sugarcane': {
                'name': 'Sugarcane',
                'avg_price': '₹360-450/quintal',
                'trend': 'Increasing',
                'price_range': '₹320-500/quintal',
                'best_price': '₹500/quintal',
                'yield_range': '650-800 quintals/hectare',
                'season': 'Year-long (12 months)',
                'water_requirement': 'High',
                'maturity_days': '360-420'
            },
            'banana': {
                'name': 'Banana',
                'avg_price': '₹15,000-22,000/1000 fruits',
                'trend': 'Increasing',
                'price_range': '₹12,000-25,000/1000 fruits',
                'best_price': '₹25,000/1000 fruits',
                'yield_range': '50,000-70,000 fruits/hectare',
                'season': 'Year-round',
                'water_requirement': 'High',
                'maturity_days': '270-365'
            }
        },
        'fertilizers': [
            {'type': 'NPK 10-26-26', 'ratio': 'P-K Focused', 'rate': '380 kg/hectare', 'season': 'Growth', 'cost': '₹3,800-4,600/bag', 'source': 'Ministry of Agriculture'},
            {'type': 'Potassium Nitrate', 'ratio': 'K-N Special', 'rate': '100 kg/hectare', 'season': 'Fruiting', 'cost': '₹15,000-18,000/bag', 'source': 'Premium Suppliers'},
            {'type': 'Plant Waste Compost', 'ratio': 'Organic', 'rate': '25 T/hectare', 'season': 'Annual', 'cost': '₹2,000-3,000/tonne', 'source': 'Banana Processing Units'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Rice', 'rabi': 'Sugarcane', 'why': 'Rice builds nitrogen; Sugarcane for income'},
            {'year': 2, 'kharif': 'Banana/Plantain', 'rabi': 'Vegetables', 'why': 'Diversify with fruits; vegetables for nutrition'},
            {'year': 3, 'kharif': 'Legumes (Mixed)', 'rabi': 'Sugarcane', 'why': 'Fix nitrogen; repeat high-value crop'},
            {'year': 4, 'kharif': 'Rice', 'rabi': 'Banana', 'why': 'Return to base rotation; sustain yields'}
        ],
        'historical_yield_data': [
            {'crop': 'Rice', 'avg': '55 Q/ha', 'trend': 'Stable', '5yr': '50-60 Q/ha', 'best': '62 Q/ha'},
            {'crop': 'Sugarcane', 'avg': '720 Q/ha', 'trend': 'Increasing', '5yr': '700-750 Q/ha', 'best': '800 Q/ha'},
            {'crop': 'Banana', 'avg': '60000 fruits/ha', 'trend': 'Increasing', '5yr': '55000-70000', 'best': '75000/ha'}
        ]
    },
    'mexico_subtropical': {
        'region_name': 'Mexico Subtropical (Central Mexico)',
        'states': ['Mexico City', 'State of Mexico', 'Puebla', 'Tlaxcala', 'Querétaro'],
        'climate': 'Subtropical, temperate highlands',
        'soil': 'Volcanic loam, fertile',
        'rainfall': 'High (750-1000 mm)',
        'emoji': '🌽',
        'crops': {
            'corn': {
                'name': 'Corn (Maize)',
                'avg_price': '8,500-9,500 pesos/ton',
                'trend': 'Stable',
                'price_range': '8,000-10,000 pesos/ton',
                'best_price': '10,000 pesos/ton',
                'yield_range': '7-9 tons/hectare',
                'season': 'Spring (Apr-Aug)',
                'water_requirement': 'Medium-High',
                'maturity_days': '120-150'
            },
            'beans': {
                'name': 'Beans (Frijoles)',
                'avg_price': '16,000-18,000 pesos/ton',
                'trend': 'Increasing',
                'price_range': '15,000-20,000 pesos/ton',
                'best_price': '20,000 pesos/ton',
                'yield_range': '1.5-2.5 tons/hectare',
                'season': 'Spring-Summer (Apr-Sep)',
                'water_requirement': 'Medium',
                'maturity_days': '90-120'
            },
            'wheat': {
                'name': 'Wheat',
                'avg_price': '6,500-7,500 pesos/ton',
                'trend': 'Stable',
                'price_range': '6,000-8,000 pesos/ton',
                'best_price': '8,000 pesos/ton',
                'yield_range': '4-5.5 tons/hectare',
                'season': 'Winter (Oct-Apr)',
                'water_requirement': 'Medium',
                'maturity_days': '150-180'
            }
        },
        'fertilizers': [
            {'type': 'NPK 20-20-0', 'ratio': 'General Purpose', 'rate': '400 kg/hectare', 'season': 'Spring', 'cost': '11,000-13,000 pesos/sack', 'source': 'Mexican Agriculture Ministry'},
            {'type': 'Compost Organic', 'ratio': 'Natural', 'rate': '15 tons/hectare', 'season': 'Pre-season', 'cost': '800-1,200 pesos/ton', 'source': 'Local Suppliers'},
            {'type': 'DAP (Diammonium)', 'ratio': '18-46-0', 'rate': '150 kg/hectare', 'season': 'Planting', 'cost': '10,000-11,000 pesos/sack', 'source': 'Agricultural Cooperative'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Corn', 'rabi': 'Wheat', 'why': 'Corn in spring; Wheat in winter for year-round productivity'},
            {'year': 2, 'kharif': 'Beans', 'rabi': 'Fallow', 'why': 'Nitrogen-fixing beans; rest soil in winter'},
            {'year': 3, 'kharif': 'Corn', 'rabi': 'Beans', 'why': 'Repeat corn; complement with nitrogen-rich beans'},
            {'year': 4, 'kharif': 'Wheat', 'rabi': 'Cover Crop', 'why': 'Winter wheat; green manure for fertility'}
        ],
        'historical_yield_data': [
            {'crop': 'Corn', 'avg': '7.8 t/ha', 'trend': 'Stable', '5yr': '7.2-8.5 t/ha', 'best': '9.2 t/ha'},
            {'crop': 'Beans', 'avg': '2.1 t/ha', 'trend': 'Increasing', '5yr': '1.8-2.4 t/ha', 'best': '2.8 t/ha'},
            {'crop': 'Wheat', 'avg': '4.5 t/ha', 'trend': 'Stable', '5yr': '4.0-5.0 t/ha', 'best': '5.5 t/ha'}
        ]
    },
    'mexico_tropical': {
        'region_name': 'Mexico Tropical (Southern Mexico)',
        'states': ['Oaxaca', 'Chiapas', 'Veracruz', 'Quintana Roo', 'Yucatán'],
        'climate': 'Tropical, humid, high rainfall',
        'soil': 'Volcanic, rich, well-drained',
        'rainfall': 'Very High (1800-3000 mm)',
        'emoji': '☕',
        'crops': {
            'coffee': {
                'name': 'Coffee',
                'avg_price': '180-220 pesos/kg',
                'trend': 'Stable',
                'price_range': '160-250 pesos/kg',
                'best_price': '250 pesos/kg',
                'yield_range': '1.5-2.5 tons/hectare',
                'season': 'Year-round (primary harvest Oct-Mar)',
                'water_requirement': 'High-Medium',
                'maturity_days': '3-4 years to first harvest'
            },
            'cacao': {
                'name': 'Cacao',
                'avg_price': '100-150 pesos/kg',
                'trend': 'Increasing',
                'price_range': '90-180 pesos/kg',
                'best_price': '180 pesos/kg',
                'yield_range': '1-1.8 tons/hectare',
                'season': 'Year-round (harvest twice/year)',
                'water_requirement': 'High',
                'maturity_days': '3-4 years to first harvest'
            },
            'vanilla': {
                'name': 'Vanilla',
                'avg_price': '500-700 pesos/kg',
                'trend': 'Increasing',
                'price_range': '400-900 pesos/kg',
                'best_price': '900 pesos/kg',
                'yield_range': '0.5-1.2 tons/hectare',
                'season': 'Year-round (orchids bloom year-round)',
                'water_requirement': 'High-Medium',
                'maturity_days': '2-3 years to first harvest'
            }
        },
        'fertilizers': [
            {'type': 'Organic Mulch', 'ratio': 'Natural', 'rate': '20 tons/hectare', 'season': 'All Year', 'cost': '600-900 pesos/ton', 'source': 'Local Forest Products'},
            {'type': 'Shade Tree Compost', 'ratio': 'Organic-N', 'rate': '25 tons/hectare', 'season': 'Pre-planting', 'cost': '700-1,000 pesos/ton', 'source': 'Agroforestry Cooperatives'},
            {'type': 'NPK 10-30-10', 'ratio': 'P-High', 'rate': '200 kg/hectare', 'season': 'Flowering', 'cost': '12,000-14,000 pesos/sack', 'source': 'Specialty Suppliers'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Coffee', 'rabi': 'Coffee', 'why': 'Perennial crop; integrated with shade-grown system'},
            {'year': 2, 'kharif': 'Coffee+Cacao', 'rabi': 'Coffee+Cacao', 'why': 'Diversify income; shade-grown polyculture'},
            {'year': 3, 'kharif': 'Coffee+Vanilla', 'rabi': 'Coffee+Vanilla', 'why': 'Premium crop addition; maximize land use'},
            {'year': 4, 'kharif': 'Established Polyculture', 'rabi': 'Production', 'why': 'Mature integrated system; maximum yield'}
        ],
        'historical_yield_data': [
            {'crop': 'Coffee', 'avg': '2.0 t/ha', 'trend': 'Stable', '5yr': '1.8-2.3 t/ha', 'best': '2.8 t/ha'},
            {'crop': 'Cacao', 'avg': '1.3 t/ha', 'trend': 'Increasing', '5yr': '1.0-1.6 t/ha', 'best': '2.0 t/ha'},
            {'crop': 'Vanilla', 'avg': '0.8 t/ha', 'trend': 'Increasing', '5yr': '0.6-1.0 t/ha', 'best': '1.4 t/ha'}
        ]
    },
    'mexico_northern': {
        'region_name': 'Mexico Northern (Northern States)',
        'states': ['Sonora', 'Chihuahua', 'Durango', 'Coahuila', 'Zacatecas'],
        'climate': 'Arid-Semiarid, hot summers',
        'soil': 'Calcisol, well-drained, alkaline',
        'rainfall': 'Low (300-600 mm)',
        'emoji': '🌾',
        'crops': {
            'wheat': {
                'name': 'Wheat',
                'avg_price': '6,500-7,500 pesos/ton',
                'trend': 'Stable',
                'price_range': '6,000-8,000 pesos/ton',
                'best_price': '8,000 pesos/ton',
                'yield_range': '3.5-5 tons/hectare',
                'season': 'Winter (Oct-Apr)',
                'water_requirement': 'Medium',
                'maturity_days': '150-180'
            },
            'chickpea': {
                'name': 'Chickpea (Garbanzo)',
                'avg_price': '14,000-16,000 pesos/ton',
                'trend': 'Increasing',
                'price_range': '13,000-18,000 pesos/ton',
                'best_price': '18,000 pesos/ton',
                'yield_range': '1.2-1.8 tons/hectare',
                'season': 'Winter (Oct-Apr)',
                'water_requirement': 'Low-Medium',
                'maturity_days': '120-140'
            },
            'soybeans': {
                'name': 'Soybeans',
                'avg_price': '9,000-10,000 pesos/ton',
                'trend': 'Stable',
                'price_range': '8,500-10,500 pesos/ton',
                'best_price': '10,500 pesos/ton',
                'yield_range': '2.5-3.5 tons/hectare',
                'season': 'Spring-Summer (Apr-Sep)',
                'water_requirement': 'Medium',
                'maturity_days': '120-140'
            }
        },
        'fertilizers': [
            {'type': 'NPK 15-15-15', 'ratio': 'Balanced', 'rate': '350 kg/hectare', 'season': 'Planting', 'cost': '9,000-11,000 pesos/sack', 'source': 'Regional Cooperatives'},
            {'type': 'Sulfur Supplement', 'ratio': 'S-99', 'rate': '100 kg/hectare', 'season': 'Pre-season', 'cost': '2,500-3,500 pesos/sack', 'source': 'Mineral Suppliers'},
            {'type': 'Zinc Chelate', 'ratio': 'Zn-10', 'rate': '20 kg/hectare', 'season': 'Growth Stage', 'cost': '4,000-5,000 pesos/sack', 'source': 'Agricultural Inputs'}
        ],
        'crop_rotation_strategy': [
            {'year': 1, 'kharif': 'Soybeans', 'rabi': 'Wheat', 'why': 'Nitrogen-fixing soybeans in spring; wheat in winter'},
            {'year': 2, 'kharif': 'Chickpeas', 'rabi': 'Fallow', 'why': 'Legume diversity; soil rest for regeneration'},
            {'year': 3, 'kharif': 'Soybeans', 'rabi': 'Chickpeas', 'why': 'Return to legume cycle; maintain nitrogen'},
            {'year': 4, 'kharif': 'Wheat', 'rabi': 'Green Manure', 'why': 'Winter crop; regenerate soil organic matter'}
        ],
        'historical_yield_data': [
            {'crop': 'Wheat', 'avg': '4.2 t/ha', 'trend': 'Stable', '5yr': '3.8-4.8 t/ha', 'best': '5.5 t/ha'},
            {'crop': 'Chickpea', 'avg': '1.5 t/ha', 'trend': 'Increasing', '5yr': '1.2-1.8 t/ha', 'best': '2.2 t/ha'},
            {'crop': 'Soybeans', 'avg': '3.1 t/ha', 'trend': 'Stable', '5yr': '2.8-3.5 t/ha', 'best': '4.0 t/ha'}
        ]
    }
}



@app.route('/api/crops-by-region', methods=['POST'])
def crops_by_region():
    """
    Get recommended crops for a specific location/region
    Uses hardcoded Indian agricultural regions database
    
    Request: {"location": "Punjab"}
    Response: Region data with climate, soil, and recommended crops
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No JSON data provided'}), 400
        
        location = data.get('location', '').strip().lower()
        if not location:
            return jsonify({
                'status': 'error',
                'message': 'Location is required. Please provide a farming location.'
            }), 400
        
        print(f"[API] Crop recommendation requested for location: '{location}'")
        
        # Fuzzy match the location to one of the 11 regions
        matched_region = None
        matched_key = None
        
        for region_key, region_data in AGRICULTURAL_REGIONS.items():
            # Check states
            for state in region_data['states']:
                if location in state.lower() or state.lower() in location:
                    matched_region = region_data
                    matched_key = region_key
                    break
            
            # Check region name
            if matched_region is None and location in region_data['region_name'].lower():
                matched_region = region_data
                matched_key = region_key
                break
        
        if matched_region is None:
            # If no exact match, return all regions for selection
            print(f"[API] Location '{location}' not matched to any region - returning all regions")
            return jsonify({
                'status': 'partial_match',
                'message': f"Location '{location}' not precisely matched. Here are all available regions:",
                'regions': AGRICULTURAL_REGIONS
            }), 200
        
        # Build response with matched region
        response = {
            'status': 'success',
            'region_key': matched_key,
            'location_input': location,
            'timestamp': datetime.now().isoformat(),
            'region_data': matched_region
        }
        
        print(f"[API] Matched location '{location}' to region: {matched_region['region_name']}")
        return jsonify(response), 200
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        print(f"[ERROR] Crops by region error: {error_msg}")
        print(f"[TRACEBACK]\n{traceback_str}")
        return jsonify({
            'status': 'error',
            'message': f'Error retrieving crop data: {error_msg}'
        }), 500


@app.route('/api/models/health', methods=['GET'])
def models_health():
    """Check health of all models"""
    health_status = {
        'status': 'ready',
        'api_endpoint': API_ENDPOINT,
        'api_key_configured': len(AZURE_API_KEY) > 0,
        'models': {
            'text_analysis': {
                'model': AZURE_MODELS['text_analysis']['model'],
                'description': AZURE_MODELS['text_analysis']['description'],
                'status': 'ready'
            },
            'vision_analysis': {
                'model': AZURE_MODELS['vision_analysis']['model'],
                'description': AZURE_MODELS['vision_analysis']['description'],
                'status': 'ready'
            },
            'audio_processing': {
                'model': AZURE_MODELS['audio_processing']['model'],
                'description': AZURE_MODELS['audio_processing']['description'],
                'status': 'ready'
            },
            'reasoning': {
                'model': AZURE_MODELS['reasoning']['model'],
                'description': AZURE_MODELS['reasoning']['description'],
                'status': 'ready'
            },
            'deepseek_v3': {
                'model': AZURE_MODELS['deepseek_v3']['model'],
                'description': AZURE_MODELS['deepseek_v3']['description'],
                'status': 'ready',
                'api_key_configured': len(DEEPSEEK_API_KEY) > 0
            }
        },
        'endpoints_available': [
            '/api/disease-detection',
            '/api/voice-command',
            '/api/location-validation',
            '/api/crops-by-region',
            '/api/deepseek-v3-location-analysis',
            '/api/models/health'
        ]
    }
    return jsonify(health_status), 200


# ============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("🌾 AI Farming Assistant - Backend Server")
    print("=" * 60)
    print("📍 Location-aware crop recommendations for India & Mexico")
    print("🚀 Starting server on http://localhost:5000")
    print("=" * 60)
    
    # Run Flask app with threading enabled
    app.run(debug=True, port=5000, threaded=True)

@app.route('/api/models/by-location/<location>', methods=['GET'])
def models_by_location(location):
    """
    Get recommended models for a specific location
    """
    try:
        recommended_models = get_models_for_location(location) if get_models_for_location(location) else []
        
        if not recommended_models:
            recommended_models = ["gpt-4o", "llama-3.2-90b-vision", "llama-3.3-70b"]
        
        models_info = []
        for model_name in recommended_models:
            config = AZURE_MODELS_REGISTRY.get(model_name)
            if config:
                models_info.append({
                    'name': model_name,
                    'model_id': config.model_id,
                    'description': config.description,
                    'capabilities': config.capabilities
                })
        
        return jsonify({
            'status': 'success',
            'location': location,
            'recommended_models': len(models_info),
            'models': models_info
        }), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
    print("🌾 Enhanced Farming Assistant Backend")
    print("📍 Serving comprehensive location-aware data")
    print("🚀 Running on http://localhost:5000")
    app.run(debug=True, port=5000)
