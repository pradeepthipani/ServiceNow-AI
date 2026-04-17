"""
AI Farming Assistant - Enhanced Backend API
Provides comprehensive location-aware farming data with recommendations,
rotation strategies, expert tips, and historical yield data
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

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
        ]
    }
}

def find_location(location_query):
    """Fuzzy location matching"""
    query_lower = location_query.lower().strip()
    
    # Direct key match
    if query_lower in LOCATION_DATABASE:
        return LOCATION_DATABASE[query_lower]
    
    # Substring or word match
    for key, data in LOCATION_DATABASE.items():
        if key in query_lower or query_lower.split()[0] in data['location'].lower():
            return data
    
    # Default fallback
    return next(iter(LOCATION_DATABASE.values()))

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Farming Assistant Backend Ready'}), 200

@app.route('/api/crop-recommendation', methods=['POST'])
def crop_recommendation():
    """Get comprehensive location-aware crop data"""
    try:
        data = request.get_json()
        location = data.get('location', 'Punjab').strip()
        
        # Find and return complete location data
        loc_data = find_location(location)
        
        return jsonify({
            'status': 'success',
            'location': loc_data['location'],
            'soil': loc_data['soil_type'],
            'weather': loc_data['weather'],
            'rainfall': loc_data['rainfall'],
            'recommendations': loc_data['top_crops'],
            'expert_recommendations': loc_data['expert_tips'],
            'crop_rotation_strategy': loc_data['rotation_strategy'],
            'historical_yield_data': loc_data['historical_yields']
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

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

if __name__ == '__main__':
    print("🌾 Enhanced Farming Assistant Backend")
    print("📍 Serving comprehensive location-aware data")
    print("🚀 Running on http://localhost:5000")
    app.run(debug=True, port=5000)
