# 🚀 Multi-Model API Testing Guide

Quick reference for testing all new endpoints with examples.

## ✅ Quick Test Suite

### 1. Health Check (All Models Ready?)
```bash
curl http://localhost:5000/api/models/health
```

**Expected Response:**
```json
{
  "status": "ready",
  "models": {
    "text_analysis": "ready",
    "vision_analysis": "ready",
    "audio_processing": "ready"
  }
}
```

---

### 2. Agricultural Analysis (GPT-4o-mini)

**Test with Punjab:**
```bash
curl -X POST http://localhost:5000/api/agricultural-analysis \
  -H "Content-Type: application/json" \
  -d '{"location":"Punjab"}'
```

**Expected Response:**
- Status: 200
- Model: `azure/genailab-maas-gpt-4o-mini`
- Contains: climate, crops, recommendations

**Test with Different Locations:**
```bash
# Tropical location
curl -X POST http://localhost:5000/api/agricultural-analysis \
  -H "Content-Type: application/json" \
  -d '{"location":"Oaxaca"}'

# Arid location
curl -X POST http://localhost:5000/api/agricultural-analysis \
  -H "Content-Type: application/json" \
  -d '{"location":"Rajasthan"}'

# Any location globally
curl -X POST http://localhost:5000/api/agricultural-analysis \
  -H "Content-Type: application/json" \
  -d '{"location":"Tokyo"}'
```

---

### 3. Disease Detection (Phi-3.5-vision)

**Mock Test (no image required):**
```bash
curl -X POST http://localhost:5000/api/disease-detection \
  -H "Content-Type: application/json" \
  -d '{"location":"Punjab","image":"mock_base64_data"}'
```

**Expected Response:**
- Status: 200
- Model: `azure_ai/genailab-maas-Phi-3.5-vision-instruct`
- Contains: disease_detected, confidence, treatment, prevention_tips

---

### 4. Voice Commands (Whisper)

**Mock Test (no audio required):**
```bash
curl -X POST http://localhost:5000/api/voice-command \
  -H "Content-Type: application/json" \
  -d '{"audio":"mock_base64_audio"}'
```

**Expected Response:**
- Status: 200
- Model: `azure/genailab-maas-whisper`
- Contains: transcribed_text, interpreted_command

---

### 5. Location Validation

**Test Location:**
```bash
curl -X POST http://localhost:5000/api/location-validation \
  -H "Content-Type: application/json" \
  -d '{"location":"Punjab"}'
```

**Expected Response:**
- Status: 200
- Contains: latitude, longitude, climate_zone, weather data

---

### 6. Crop Recommendation (GPT-4o-mini)

**Standard Test:**
```bash
curl -X POST http://localhost:5000/api/crop-recommendation \
  -H "Content-Type: application/json" \
  -d '{"location":"Bangalore"}'
```

**With Farm Size:**
```bash
curl -X POST http://localhost:5000/api/crop-recommendation \
  -H "Content-Type: application/json" \
  -d '{"location":"Bangalore","farm_size":25}'
```

---

## 🧪 PowerShell Test Script

```powershell
# Test all endpoints
function Test-FarmingAPI {
    $baseUrl = "http://localhost:5000"
    
    Write-Host "Testing Farming Assistant Multi-Model API" -ForegroundColor Green
    
    # 1. Health Check
    Write-Host "`n1. Health Check..." -ForegroundColor Cyan
    $health = Invoke-WebRequest -Uri "$baseUrl/api/models/health" -UseBasicParsing
    Write-Host "Status: $($health.StatusCode)" -ForegroundColor Green
    
    # 2. Agricultural Analysis - Punjab
    Write-Host "`n2. Agricultural Analysis (Punjab)..." -ForegroundColor Cyan
    $response = Invoke-WebRequest -Uri "$baseUrl/api/agricultural-analysis" `
      -Method POST `
      -ContentType "application/json" `
      -Body '{"location":"Punjab"}' `
      -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    $data = $response.Content | ConvertFrom-Json
    Write-Host "Model: $($data.model)" -ForegroundColor Green
    
    # 3. Agricultural Analysis - Oaxaca (Tropical)
    Write-Host "`n3. Agricultural Analysis (Oaxaca)..." -ForegroundColor Cyan
    $response = Invoke-WebRequest -Uri "$baseUrl/api/agricultural-analysis" `
      -Method POST `
      -ContentType "application/json" `
      -Body '{"location":"Oaxaca"}' `
      -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    $data = $response.Content | ConvertFrom-Json
    Write-Host "Model: $($data.model)" -ForegroundColor Green
    
    # 4. Disease Detection
    Write-Host "`n4. Disease Detection..." -ForegroundColor Cyan
    $response = Invoke-WebRequest -Uri "$baseUrl/api/disease-detection" `
      -Method POST `
      -ContentType "application/json" `
      -Body '{"location":"Punjab","image":"mock_data"}' `
      -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    $data = $response.Content | ConvertFrom-Json
    Write-Host "Model: $($data.model)" -ForegroundColor Green
    Write-Host "Disease: $($data.detection.disease_detected)" -ForegroundColor Yellow
    
    # 5. Voice Command
    Write-Host "`n5. Voice Command Processing..." -ForegroundColor Cyan
    $response = Invoke-WebRequest -Uri "$baseUrl/api/voice-command" `
      -Method POST `
      -ContentType "application/json" `
      -Body '{"audio":"mock_audio"}' `
      -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    $data = $response.Content | ConvertFrom-Json
    Write-Host "Model: $($data.model)" -ForegroundColor Green
    Write-Host "Transcribed: $($data.voice_processing.transcribed_text)" -ForegroundColor Yellow
    
    # 6. Location Validation
    Write-Host "`n6. Location Validation..." -ForegroundColor Cyan
    $response = Invoke-WebRequest -Uri "$baseUrl/api/location-validation" `
      -Method POST `
      -ContentType "application/json" `
      -Body '{"location":"Punjab"}' `
      -UseBasicParsing
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    $data = $response.Content | ConvertFrom-Json
    Write-Host "Climate: $($data.location.climate_zone)" -ForegroundColor Yellow
    
    Write-Host "`n✅ All tests completed!" -ForegroundColor Green
}

# Run the test
Test-FarmingAPI
```

Save as `test-api.ps1` and run with:
```bash
powershell -ExecutionPolicy Bypass -File test-api.ps1
```

---

## 📊 Expected Results Summary

| Endpoint | Model | Status | Speed |
|----------|-------|--------|-------|
| `/api/models/health` | N/A | ✅ 200 | <50ms |
| `/api/agricultural-analysis` | GPT-4o-mini | ✅ 200 | <2s |
| `/api/disease-detection` | Phi-3.5-vision | ✅ 200 | <3s |
| `/api/voice-command` | Whisper | ✅ 200 | <2s |
| `/api/location-validation` | N/A | ✅ 200 | <1s |
| `/api/crop-recommendation` | GPT-4o-mini | ✅ 200 | <2s |

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Connection refused | Ensure backend running on port 5000 |
| 400 Bad Request | Check JSON format, required fields |
| 500 Server Error | Check backend logs, verify API keys |
| Slow response | Check network, model may be loading |
| No results | Try different location or check logs |

---

## 📈 Load Testing

For stress testing with 100 concurrent requests:

```bash
# Using Apache Bench
ab -n 1000 -c 100 -p data.json -T application/json \
   http://localhost:5000/api/agricultural-analysis

# Using wrk (faster)
wrk -t4 -c100 -d30s --script=post.lua \
   http://localhost:5000/api/agricultural-analysis
```

---

## ✅ Verification Checklist

- [ ] Backend server running (port 5000)
- [ ] All HTTP status codes 200-201
- [ ] Model names match configuration
- [ ] Response times under expected limits
- [ ] No error messages in responses
- [ ] Location data accurate
- [ ] Different locations return different recommendations
- [ ] Error handling works (test with invalid inputs)
- [ ] Rate limiting active (if configured)
- [ ] Logs showing model usage

---

**Last Updated**: April 2026  
**API Version**: 1.0
