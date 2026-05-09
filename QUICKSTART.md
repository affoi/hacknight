# SecureCommute AI - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
cd securecommute-ai
pip install -r requirements.txt
```

### Step 2: Start the Server
```bash
uvicorn app:app --reload
```

The API will be running at: **http://localhost:8000**

### Step 3: Test the API

#### Option A: Use Swagger UI (Recommended for Demo)
Open your browser and go to: **http://localhost:8000/docs**

Click on "POST /recommend" → "Try it out" → Enter:
```json
{
  "source": "Yelahanka",
  "destination": "Indiranagar",
  "time": "8:30 AM",
  "priority": "budget"
}
```

**Try different priorities**: `time`, `budget`, `comfort`, `safety`, `shortest_distance`

#### Option B: Use cURL
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "source": "Yelahanka",
    "destination": "MG Road",
    "time": "8:30 AM"
  }'
```

#### Option C: Use Python
```python
import requests

response = requests.post(
    "http://localhost:8000/recommend",
    json={
        "source": "Yelahanka",
        "destination": "MG Road",
        "time": "8:30 AM"
    }
)
print(response.json())
```

## 🎯 Demo Scenarios

### Scenario 1: Budget Priority - Cheapest Route
```json
{
  "source": "Yelahanka",
  "destination": "Indiranagar",
  "time": "8:30 AM",
  "priority": "budget"
}
```
**Expected**: BMTC + Metro (₹60, 52 min, explains 75% cost savings)

### Scenario 2: Time Priority - Fastest Route
```json
{
  "source": "Yelahanka",
  "destination": "Indiranagar",
  "time": "8:30 AM",
  "priority": "time"
}
```
**Expected**: Cab + Metro (₹247, 39 min, emphasizes speed optimization)

### Scenario 3: Comfort Priority - Most Comfortable
```json
{
  "source": "Yelahanka",
  "destination": "Indiranagar",
  "time": "2:00 PM",
  "priority": "comfort"
}
```
**Expected**: Cab + Metro (₹259, AC transport, minimal transfers)

### Scenario 4: Safety Priority - Late Night
```json
{
  "source": "Yelahanka",
  "destination": "MG Road",
  "time": "11:00 PM",
  "priority": "safety"
}
```
**Expected**: Direct Cab (₹385, secure door-to-door transport)

### Scenario 5: Compare All Priorities
Run the same route with all 4 priorities to show different recommendations!

## 🎓 Hackathon Demo Tips

1. **Start with Health Check**: Show `GET /` returns "SecureCommute AI Running"
2. **Open Swagger Docs**: Demonstrate interactive API documentation
3. **Run Multiple Scenarios**: Show different recommendations for different conditions
4. **Highlight AI Reasoning**: Point out the explainable AI explanations
5. **Show Security Layer**: Explain how validation prevents unsafe suggestions
6. **Emphasize Multi-Factor**: Mention traffic, weather, metro, school rush, parking analysis

## 🔍 Key Features to Highlight

✅ **Explainable AI** - Every recommendation includes detailed reasoning  
✅ **Security Validation** - Prevents unsafe or unrealistic suggestions  
✅ **Multi-Factor Analysis** - Considers 5+ commute factors  
✅ **Bengaluru-Specific** - Tailored for local traffic and metro network  
✅ **Clean API Design** - RESTful endpoints with proper error handling  

## 📊 Response Fields Explained

- **priority**: User's selected priority (time/budget/comfort/safety)
- **recommended_route**: The suggested route with specific transport modes
- **transport_mode**: Type of transport (Direct Metro, Hybrid BMTC + Metro, Direct Cab, etc.)
- **nearest_metro_station_used**: Metro station used for hybrid routes (null for direct routes)
- **eta_minutes**: Estimated time in minutes
- **estimated_cost**: Estimated cost in INR (₹)
- **estimated_wait_time_minutes**: Expected waiting time for transport
- **confidence_score**: AI confidence level (70%-98%)
- **reason**: AI-generated explanation with priority-specific insights
- **traffic**: Current traffic level (Light/Moderate/Heavy)
- **weather**: Weather condition (Clear/Cloudy/Rainy)
- **risk_level**: Safety assessment (Low/Medium/High)
- **safety_status**: Validation result from security layer

## 🏆 What Makes This Special

1. **Personalized Priorities** - Adapts to user needs (time/budget/comfort/safety)
2. **Cost Transparency** - Shows estimated costs (₹15-500)
3. **Waiting Time Prediction** - Realistic wait times (2-12 min)
4. **Confidence Scoring** - AI confidence levels (70-98%)
5. **Multi-Modal Intelligence** - Combines BMTC, Metro, and Cab intelligently
6. **Realistic Metro Mapping** - Based on actual Bengaluru metro network
7. **Explainable AI** - Different reasoning for each priority
8. **Tradeoff Analysis** - Explains cost vs time vs comfort decisions
9. **Safety-first** - Validates every recommendation + late-night safety priority
10. **Context-aware** - Considers local Bengaluru factors and time of day
11. **Demo-ready** - Clean, professional, easy to understand

---

**Ready to impress the judges! 🚀**
