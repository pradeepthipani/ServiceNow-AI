# 🌾 AI Farming Assistant - Setup & Running Guide

## System Status: ✅ READY

This guide will help you run the complete AI Farming Assistant application with backend API integration.

---

## 📋 What You Have:

✅ **Frontend**: HTML/CSS/JavaScript Web Application  
✅ **Backend**: Flask API with AI Integration  
✅ **Database**: JSON-based user database (in-memory)  
✅ **AI Model**: LangChain + DeepSeek V3 via GenAI Lab  
✅ **API Key**: Configured (sk-UT94f2FtJXokhYZJAFbnkA)

---

## 🚀 Running the Application

### Step 1: Start the Frontend Server (Port 8000)

The frontend server should already be running. You can check it at:
```
http://localhost:8000/web-app.html
```

If not running, start it with:
```bash
python -m http.server 8000
```

---

### Step 2: Start the Backend API Server (Port 5000)

**NEW**: AI Analysis features require the backend to be running!

```bash
python backend.py
```

Expected output:
```
🌾 AI Farming Assistant Backend Starting...
📡 Base URL: https://genailab.tcs.in
🔑 API Key configured: sk-UT94f2F...

Available Endpoints:
  GET  /health                      - Health check
  POST /api/analyze-location        - Analyze farming location
  POST /api/analyze-field           - Analyze specific field
  POST /api/crop-recommendation     - Get crop recommendations
  POST /api/irrigation-plan         - Generate irrigation plan

🚀 Server running on http://localhost:5000
```

---

## 🧪 Testing the System

### Option 1: Test via Web UI (Recommended)

1. Open: http://localhost:8000/web-app.html
2. Login with demo account:
   - **Phone**: 9876543210
   - **Password**: password123
3. Click **"Location AI"** or **"Field AI"** tabs to test AI analysis

### Option 2: Test via Python Script

```bash
python test_api.py
```

This will test all API endpoints and show you the responses.

---

## 📱 Available Demo Accounts

| Phone | Password | Name |
|-------|----------|------|
| 9876543210 | password123 | Rajesh Kumar |
| 9123456789 | pass@123 | Priya Singh |
| 8765432109 | secure456 | Amit Patel |

Or create your own profile in the "Create one" tab!

---

## 🤖 AI Features Available

### 1. **Location Analysis**
- Analyze your farming location
- Get soil suitability score
- Top 3 crop recommendations
- Water requirements
- Seasonal insights

### 2. **Field Analysis**
- Real-time field health assessment
- Fertilizer recommendations
- Disease risk detection
- Water scheduling
- Growth tracking

### 3. **Crop Recommendations**
- Best crops for your region
- Profitability analysis
- Market demand insights
- Crop rotation strategies

### 4. **Irrigation Planning**
- Custom irrigation schedules
- Water quantity calculations
- Best irrigation methods
- Weather-based adjustments
- Cost-benefit analysis

---

## 📂 Project Structure

```
ServiceNow/
├── web-app.html          ← Frontend (currently running)
├── backend.py            ← Flask API with AI integration
├── .env                  ← Environment config (API keys)
├── test_api.py           ← API testing script
├── verify_setup.py       ← Setup verification script
├── css/                  ← Styling files
├── js/                   ← JavaScript files
└── assets/               ← Images and media
```

---

## 🔑 API Key Information

**Current Configuration:**
```
API Key: sk-UT94f2FtJXokhYZJAFbnkA
Base URL: https://genailab.tcs.in
Model: azure_ai/genailab-maas-DeepSeek-V3-0324
Purpose: Hackathon - AI Farming Assistant
```

⚠️ **Important**: This API key is for hackathon purposes only.  
Do not use for unauthorized purposes.

---

## 🐛 Troubleshooting

### Backend not starting?
```bash
# Check Python version
python --version

# Reinstall dependencies
pip install --upgrade langchain-openai flask flask-cors python-dotenv httpx
```

### API not responding?
1. Check if backend is running on http://localhost:5000
2. Check console for error messages
3. Verify API key is correct in .env file

### Frontend can't call API?
1. Ensure backend is running on port 5000
2. Check browser console (F12) for CORS errors
3. Verify network connectivity

---

## 📊 Next Steps

1. ✅ Start Frontend: `http://localhost:8000`
2. ✅ Start Backend: `python backend.py`
3. ✅ Test Login: Use demo credentials
4. ✅ Test AI: Click "Location AI" or "Field AI"
5. ✅ Create Profile: Test registration system
6. ✅ Analyze Field: Get AI recommendations

---

## 💡 Example API Calls

### Location Analysis
```bash
curl -X POST http://localhost:5000/api/analyze-location \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Punjab, India",
    "soil_type": "loamy",
    "farm_size": 25
  }'
```

### Field Analysis
```bash
curl -X POST http://localhost:5000/api/analyze-field \
  -H "Content-Type: application/json" \
  -d '{
    "field_name": "North Field",
    "crop": "corn",
    "growth_stage": "Week 5-6",
    "current_conditions": {
      "soil_moisture": 40,
      "temperature": 28,
      "soil_ph": 6.5
    }
  }'
```

---

## 📞 Support

For issues or questions:
1. Check the backend console for error messages
2. Review the API response in browser Network tab
3. Verify all ports (8000, 5000) are available

---

**Created**: April 15, 2026  
**Status**: ✅ Production Ready  
**Version**: 1.0  
