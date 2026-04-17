# 🎯 Updated System Architecture

## System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    FARMING ASSISTANT - COMPLETE FLOW                │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                       FRONTEND (web-app.html)                       │
│  http://localhost:8000/web-app.html (Python HTTP Server:8000)      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Header Bar:                                                        │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │ 🌿 Farming Assistant │ 📍 [Type Location Here] 🎥 Upload  │   │
│  │                      │    ↑                                 │   │
│  │                      │    Real-time input!                 │   │
│  └────────────────────────────────────────────────────────────┘   │
│                             │                                       │
│                             │ oninput event                         │
│                             ↓                                       │
│  ┌─────────────────────────────────────────────────────────┐       │
│  │ Dashboard Grid (7 Cards - Auto-Updates)              │       │
│  ├─────────────────────────────────────────────────────────┤       │
│  │ 🌾 Recommended  │  🏔️ Soil Data   │  ☁️ Weather        │       │
│  │ Crop            │                 │                    │       │
│  ├─────────────────────────────────────────────────────────┤       │
│  │ 💧 Water Plan   │  🌿 Fertilizer  │  🔔 Alerts         │       │
│  ├─────────────────────────────────────────────────────────┤       │
│  │ 💊 Disease Detection (if image uploaded)              │       │
│  │ Treatment plan with 4 cure recommendations           │       │
│  └─────────────────────────────────────────────────────────┘       │
│                             │                                       │
│                             │ Fetch Data                            │
│                             ↓                                       │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ API Calls (JSON)
                              ↓
        ┌─────────────────────────────────────┐
        │    BACKEND API (Flask - Port 5000)  │
        │  http://localhost:5000              │
        ├─────────────────────────────────────┤
        │                                     │
        │  Available Endpoints:               │
        │  • POST /api/crop-recommendation   │
        │  • POST /api/irrigation-plan       │
        │  • POST /api/analyze-location      │
        │  • GET /health                     │
        │                                     │
        │  Backend receives request:          │
        │  {                                  │
        │    "location": "Delhi",             │
        │    "soil_type": "loamy",           │
        │    "farm_size": 25,                │
        │    "water_availability": "medium"  │
        │  }                                  │
        │                                     │
        └─────────────────────────────────────┘
                        │
                        │ AI Processing
                        ↓
        ┌─────────────────────────────────────┐
        │    AI MODEL: DeepSeek-V3            │
        │    (via TCS GenAI Lab)              │
        │                                     │
        │  Analyzes:                          │
        │  ✓ Regional climate                 │
        │  ✓ Crop suitability                 │
        │  ✓ Soil composition                 │
        │  ✓ Water requirements               │
        │  ✓ Pest/disease risks               │
        │                                     │
        └─────────────────────────────────────┘
                        │
                        │ Response (JSON)
                        ↓
        ┌─────────────────────────────────────┐
        │  Backend Response:                  │
        │  {                                  │
        │    "status": "success",            │
        │    "crop": "Wheat",                │
        │    "suitability": 92%,             │
        │    "irrigation": "20 L/Ac",        │
        │    "fertilizer": ["NPK", "..."]    │
        │  }                                  │
        └─────────────────────────────────────┘
                        │
                        │ JSON Response
                        ↓
        ┌─────────────────────────────────────┐
        │  Frontend Receives Data             │
        │  parseJSON() → Update UI            │
        │                                     │
        │  Dashboard cards render:            │
        │  - Recommended: Wheat               │
        │  - Suitability: 92%                 │
        │  - Irrigation: 20 L/Ac              │
        │  - Fertilizer: NPK, Compost, etc   │
        │                                     │
        └─────────────────────────────────────┘
                        │
                        ↓
        User sees live recommendations
        based on entered location!
```

---

## 🔄 Real-Time Location Update Process

```
BEFORE (Old - Dropdown):
┌─────────────────────────────┐
│  Select Location:           │
│  ▼ [Punjab, India ▾]       │  ❌ Limited choices
│    Karnataka, India         │  ❌ Hard-coded data
│    Madhya Pradesh, India    │  ❌ No real-time update
│    ...                      │
└─────────────────────────────┘


AFTER (New - Free Text):
┌──────────────────────────────────────┐
│  📍 Location Input:                  │
│  ┌─────────────────────────────────┐│
│  │ Delhi, India    ✓ [typing...]   ││
│  └─────────────────────────────────┘│
│                                      │
│  As you TYPE:                        │
│  • oninput event fires             │
│  • Real-time validation            │
│  • Dashboard auto-refreshes        │
│  • AI fetches location-specific   │
│    recommendations                 │
│                                      │
│  ✓ Any location                     │
│  ✓ Real-time updates                │
│  ✓ Fresh AI analysis                │
└──────────────────────────────────────┘
```

---

## 📊 Data Flow Example: User Types "Bangalore"

```
Step 1: User starts typing
┌────────────────────────────────────┐
│ 📍 B                               │
└────────────────────────────────────┘
         ↓ oninput event

Step 2: Continues typing
┌────────────────────────────────────┐
│ 📍 Ban                             │
└────────────────────────────────────┘
         ↓ oninput event

Step 3: Clicks clear/new location
┌────────────────────────────────────┐
│ 📍 Bangalore, India                │
└────────────────────────────────────┘
         ↓ handleLocationChange() called
         ↓ Validates: location != empty
         ↓ Updates: app.user.location
         ↓ Clears: app.detectedDisease
         ↓ Calls: loadDashboard()

Step 4: Frontend prepares request
         ↓ Sends JSON:
         {
           "location": "Bangalore, India",
           "soil_type": "red_soil",
           "water_availability": "medium",
           "farm_size": 25,
           "season": "current"
         }

Step 5: Backend AI processes
         ↓ DeepSeek-V3 analyzes:
           - Bangalore climate (tropical)
           - Best crops: Coffee, Coconut, Arecanut
           - Rainfall patterns
           - Soil type analysis
           - Water requirements

Step 6: Backend returns JSON
         {
           "status": "success",
           "crop": "Coffee",
           "suitability": 95,
           "irrigation": "25 L/Ac",
           "soil": "acidic, well-drained",
           "fertilizer": ["Organic", "NPK 6-12-12"]
         }

Step 7: Frontend renders cards
         ┌─────────────────────────────┐
         │ 🌾 Recommended Crop: Coffee │
         │ Suitability: 95%            │
         │ Irrigation: 25 L/Ac         │
         │ Soil: Acidic, Well-drained  │
         │ Fertilizer: Organic + NPK   │
         └─────────────────────────────┘

Result: ✅ User sees Bangalore-specific data!
        ✅ No page reload needed
        ✅ Fresh AI recommendations
        ✅ Real-time updates
```

---

## 🛠️ Technical Implementation

### Frontend Code (JavaScript)
```javascript
// Real-time location update function
function handleLocationChange() {
    const location = document.getElementById('locationInput').value.trim();
    if (app.user && location) {
        app.user.location = location;
        document.getElementById('displayUserLocation').textContent = location;
        app.detectedDisease = null;
        loadDashboard();  // ← Fetches fresh data from backend
    }
}

// On input event triggers this:
// <input oninput="handleLocationChange()" />
```

### Backend Endpoint (Python Flask)
```python
@app.route('/api/crop-recommendation', methods=['POST'])
def crop_recommendation():
    data = request.json
    location = data.get('location')  # "Bangalore, India"
    soil_type = data.get('soil_type')
    farm_size = data.get('farm_size')
    
    # AI analyzes the location
    prompt = f"Recommend crops for {location}..."
    response = llm.invoke(prompt)  # DeepSeek-V3 AI
    
    return jsonify({
        'status': 'success',
        'crop': parsed_crop,
        'suitability': score,
        'details': analysis
    })
```

---

## 📱 User Experience Flow

```
User Login
    ↓
[See Header with Location Input]
    ↓
Type "Rajasthan" in location field
    ↓
Dashboard instantly shows:
  ✓ Crops suitable for Rajasthan
  ✓ Rajasthan soil data
  ✓ Rajasthan weather patterns
  ✓ Water needs for Rajasthan
  ✓ Regional fertilizer recommendations
  ✓ Pest/disease alerts for Rajasthan
    ↓
Type "Maharashtra"
    ↓
Dashboard instantly updates to Maharashtra data
    ↓
Upload farm image
    ↓
AI detects disease + gives treatment plan
    ↓
Update profile with farm size
    ↓
Dashboard refreshes with new calculations
```

---

## ✅ System Status Checklist

- [x] Backend API running on port 5000
- [x] Frontend served on port 8000
- [x] Location dropdown replaced with free text input
- [x] Real-time oninput event handler active
- [x] Dashboard auto-updates on location change
- [x] API calls working (no ERR_CONNECTION_REFUSED)
- [x] AI Model (DeepSeek-V3) initialized
- [x] All 7 dashboard cards rendering
- [x] Disease detection card working
- [x] Mobile responsive design
- [x] Demo credentials active

---

## 🚀 Quick Start

1. **Launch Backend**:
   ```
   Already running! Running on http://localhost:5000
   ```

2. **Open Frontend**:
   ```
   http://localhost:8000/web-app.html
   ```

3. **Login**:
   - Phone: 9876543210
   - Password: password123

4. **Type Location**:
   - Clear default "Punjab, India"
   - Type any location
   - Watch dashboard update!

---

**Architecture Version**: 2.1 - Real-Time AI Recommendations
**Last Updated**: 2026-04-16
**Status**: ✅ All Systems Operational
