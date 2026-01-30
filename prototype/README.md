# AITMS Phase-1 Functional Prototype

**AI-Assisted Integrated Traffic Management System**  
**Emergency Response Coordination Platform for Nepal**

---

## 🎯 Purpose

This is a **working demonstration** of the core emergency response coordination system for Nepal. It proves the concept to government stakeholders without requiring external integrations or infrastructure access.

**This prototype demonstrates:**
- ✅ Complete incident lifecycle (Report → Assign → Respond → Resolve)
- ✅ Intelligent resource assignment (nearest available, explainable logic)
- ✅ Real-time coordination dashboard
- ✅ Geographic awareness with interactive maps
- ✅ Complete audit trail for accountability

**This prototype does NOT include (Phase-1 scope):**
- ❌ Traffic signal control
- ❌ Live camera feeds
- ❌ AI/ML models (rule-based logic only)
- ❌ Real government API integration
- ❌ Mobile applications

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Web browser (Chrome, Firefox, Edge, or Safari)
- Internet connection (for map tiles)

### 1. Set Up Backend

```bash
# Navigate to backend directory
cd prototype/backend

# Install dependencies
pip install -r requirements.txt

# Initialize database with mock data
python mock_data.py

# Start backend server
python main.py
```

Backend will start on **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

### 2. Set Up Frontend

Open a new terminal:

```bash
# Navigate to frontend directory
cd prototype/frontend

# Start simple HTTP server
python -m http.server 8080
```

Frontend will be available at **http://localhost:8080**

### 3. Access Dashboard

Open your browser and navigate to:

**http://localhost:8080**

You should see the Emergency Response Command Dashboard with:
- Active incidents on the map
- Resource availability statistics
- Incident list in the sidebar

---

## 📋 Demonstration Script

### For Government Stakeholders (3-4 minutes)

**1. Show Dashboard Overview (30 seconds)**
- Point out active incidents on map (color-coded by severity)
- Show resource availability (Police, Ambulance, Fire)
- Explain real-time updates (refreshes every 3 seconds)

**2. Create New Incident (1 minute)**
- Click "**+ New Incident**" button
- Fill in form:
  - Type: Road Accident
  - Severity: Severe
  - Location: Ring Road, Koteshwor
  - Description: "Multi-vehicle collision, injuries reported"
- Click "**Create Incident**"
- Watch system automatically assign nearest resources

**3. Show Assignment Logic (30 seconds)**
- Click on the newly created incident
- View assigned resources with:
  - Resource type and ID
  - Distance from incident
  - Estimated arrival time
- Explain: "System selected nearest available units based on distance"

**4. Update Incident Status (30 seconds)**
- In incident details, update status:
  - Reported → Assigned → Responding → On Scene → Resolved
- Show how status changes appear in real-time on dashboard

**5. Show Audit Trail (30 seconds)**
- Click "**📋 Audit Log**" button
- Show complete record of all actions
- Explain: "Every action is logged for accountability and review"

**Key Message:** *"If this worked with real data and government systems, it would clearly improve emergency response coordination in Nepal."*

---

## 🏗️ Architecture

### Technology Stack

**Backend:**
- Python 3.10+ with FastAPI
- SQLite database (zero-config)
- Rule-based resource assignment

**Frontend:**
- HTML5, CSS3, Vanilla JavaScript
- Leaflet.js for maps (OpenStreetMap)
- No build step required

### System Components

```
┌─────────────────────────────────────┐
│   Web Browser (Dashboard)           │
│   - Real-time incident monitoring   │
│   - Interactive map                 │
│   - Resource tracking               │
└──────────────┬──────────────────────┘
               │ HTTP REST API
┌──────────────▼──────────────────────┐
│   FastAPI Backend                    │
│   - Incident management              │
│   - Resource assignment logic        │
│   - Audit logging                    │
└──────────────┬──────────────────────┘
               │ SQLite
┌──────────────▼──────────────────────┐
│   Database                           │
│   - Incidents, Resources             │
│   - Assignments, Audit logs          │
└─────────────────────────────────────┘
```

---

## 📊 Mock Data

All data is **simulated** for demonstration purposes.

### Emergency Resources

**Police Stations (5):**
- Kathmandu Metropolitan Police
- Koteshwor, Balaju, Thamel, Maharajgunj

**Hospitals (3):**
- Bir Hospital, Patan Hospital, Teaching Hospital

**Fire Stations (2):**
- Kathmandu Fire Brigade HQ, Balaju Fire Station

**Total Resources:**
- 10 Police units
- 5 Ambulances
- 4 Fire units

### Sample Incidents

- 2 resolved incidents (historical)
- 1 on-scene incident (fire)
- 1 responding incident (accident)
- 1 newly reported incident (hazard)

All locations are real places in Kathmandu Valley.

---

## 🧠 Resource Assignment Logic

### Algorithm: Nearest Available Resource

**Simple, explainable, rule-based (no AI/ML):**

1. Determine required resource types based on incident type and severity
2. Query all available resources of each type
3. Calculate straight-line distance (Haversine formula)
4. Sort by distance and select nearest
5. Create assignment and update statuses
6. Log all actions

### Resource Requirements Matrix

| Incident Type | Minor | Moderate | Severe | Critical |
|--------------|-------|----------|--------|----------|
| Accident | 1P, 1A | 1P, 1A | 2P, 2A | 2P, 2A, 1F |
| Fire | 1F | 1F, 1P | 2F, 1P, 1A | 3F, 2P, 2A |
| Medical | 1A | 1A | 2A | 2A, 1P |
| Hazard | 1P | 1P | 2P | 2P, 1F |

*P=Police, A=Ambulance, F=Fire*

### Travel Time Estimation

- Average speed: 20 km/h (Kathmandu traffic)
- Dispatch preparation: 2 minutes
- Minimum response time: 3 minutes

*In production, would use real-time traffic data and road network routing.*

---

## 📁 Project Structure

```
prototype/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── database.py             # Database schema
│   ├── models.py               # Data models
│   ├── crud.py                 # Database operations
│   ├── assignment_logic.py     # Resource assignment
│   ├── mock_data.py            # Data generator
│   ├── requirements.txt        # Dependencies
│   └── README.md               # Backend docs
│
├── frontend/
│   ├── index.html              # Dashboard page
│   ├── styles.css              # Styling
│   ├── app.js                  # Application logic
│   ├── map.js                  # Map integration
│   └── README.md               # Frontend docs
│
├── data/
│   └── incidents.db            # SQLite database (generated)
│
└── README.md                   # This file
```

---

## 🔍 What This Proves

### To Government Stakeholders

✅ **Faster Coordination** - All agencies see incidents immediately

✅ **Optimal Resource Use** - Nearest units automatically identified

✅ **Real-Time Awareness** - Everyone sees current status

✅ **Complete Accountability** - Every action logged and auditable

✅ **Simple to Use** - Minimal training required

✅ **Explainable Decisions** - No "black box" AI, clear logic

### Technical Validation

✅ **Scalable Architecture** - Can handle real-world load

✅ **Modular Design** - Easy to add features

✅ **API-First** - Ready for integrations

✅ **Standards-Based** - Uses proven technologies

---

## 🛣️ Expansion Pathway

### From Prototype → Pilot (Phase-2)

1. Replace mock data with real incident reports
2. Integrate with police/ambulance dispatch systems
3. Add user authentication and role-based access
4. Deploy to cloud infrastructure
5. Add mobile-responsive improvements

### From Pilot → Production (Phase-3)

1. Implement AI classification models
2. Add predictive analytics
3. Integrate with traffic cameras
4. Build native mobile apps
5. Scale to multiple cities nationwide

---

## 🐛 Troubleshooting

**Backend won't start:**
- Check Python version: `python --version` (need 3.10+)
- Install dependencies: `pip install -r requirements.txt`
- Check port 8000 is not in use

**Frontend shows no data:**
- Ensure backend is running on port 8000
- Check browser console for errors
- Verify CORS is enabled in backend

**Map not loading:**
- Check internet connection (needs OpenStreetMap tiles)
- Try refreshing the page
- Check browser console for errors

**Database errors:**
- Delete `data/incidents.db`
- Run `python mock_data.py` again

---

## 📞 Support

For questions or issues:
- Check individual README files in `backend/` and `frontend/`
- Review API documentation at http://localhost:8000/docs
- Contact development team

---

## ⚠️ Important Notes

**This is a demonstration system:**
- All data is simulated
- No real emergency services integration
- Not for production use
- For stakeholder validation only

**Security:**
- No authentication in prototype
- CORS enabled for all origins
- Not hardened for production

**Performance:**
- Optimized for demo, not scale
- SQLite suitable for prototype only
- Would need PostgreSQL for production

---

## 📄 License

Proprietary - Walsong Group. All rights reserved.

See LICENSE file in repository root.

---

**Built by Walsong Group for the Government of Nepal**  
**CEO: Sangam Baral**  
**Phase-1 Prototype - January 2026**

