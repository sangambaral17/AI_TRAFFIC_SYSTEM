# AITMS Phase-1 Prototype - Frontend

Web-based command dashboard for emergency response coordination.

## Overview

Professional, government-facing dashboard providing:
- Real-time incident monitoring
- Interactive map visualization
- Resource status tracking
- Incident lifecycle management
- Complete audit trail access

## Technology Stack

- **HTML5** - Semantic structure
- **CSS3** - Modern styling with CSS Grid and Flexbox
- **Vanilla JavaScript** - No frameworks, pure ES6+
- **Leaflet.js** - Interactive maps with OpenStreetMap

## Project Structure

```
frontend/
├── index.html          # Main dashboard page
├── styles.css          # Complete styling
├── app.js              # Application logic and API integration
├── map.js              # Map visualization
└── README.md           # This file
```

## Setup Instructions

### Option 1: Python HTTP Server (Recommended)

```bash
cd prototype/frontend
python -m http.server 8080
```

Then open: http://localhost:8080

### Option 2: Any Static Server

The frontend is pure HTML/CSS/JS with no build step. Any static file server works:

```bash
# Node.js http-server
npx http-server -p 8080

# PHP
php -S localhost:8080
```

## Features

### Dashboard Overview

- **Statistics Cards**: Active incidents and available resources
- **Resource Breakdown**: Real-time counts by type (Police, Ambulance, Fire)
- **Incident List**: All active incidents with status and severity
- **Interactive Map**: Geographic visualization of incidents and resources

### Incident Management

- **Create Incident**: Report new emergencies with type, severity, location, and description
- **Auto-Assignment**: System automatically assigns nearest available resources
- **Status Updates**: Track incident through lifecycle (Reported → Assigned → Responding → On Scene → Resolved)
- **Details View**: Complete incident information with assigned resources

### Map Visualization

- **Incident Markers**: Color-coded by severity with animated pulse effect
- **Resource Markers**: Show all emergency units with availability status
- **Interactive Popups**: Click markers for quick information
- **Auto-Centering**: Map adjusts to show all active incidents

### Audit Trail

- **Complete Logging**: Every action recorded with timestamp and user
- **Searchable History**: View recent system activity
- **Accountability**: Full transparency for government review

## Real-Time Updates

Dashboard automatically refreshes every 3 seconds to show:
- New incidents
- Status changes
- Resource availability
- Assignment updates

## User Interface

### Color Coding

**Severity Levels:**
- 🟢 Minor: Green
- 🟡 Moderate: Yellow
- 🟠 Severe: Orange
- 🔴 Critical: Red

**Status Indicators:**
- Reported: Blue
- Assigned: Purple
- Responding: Yellow
- On Scene: Orange
- Resolved: Green

### Responsive Design

- Desktop-optimized (1920x1080 recommended)
- Tablet-compatible
- Mobile-responsive sidebar

## API Integration

Frontend communicates with backend via REST API:

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

### Key Endpoints Used

- `GET /api/incidents` - Load all incidents
- `POST /api/incidents` - Create new incident
- `PATCH /api/incidents/{id}/status` - Update status
- `GET /api/resources` - Load all resources
- `GET /api/audit` - Load audit logs
- `GET /api/incidents/stats/summary` - Dashboard statistics

## Demonstration Flow

### For Stakeholders (3-4 minutes)

1. **Show Dashboard** (30 seconds)
   - Point out active incidents on map
   - Explain resource availability
   - Show color coding

2. **Create New Incident** (1 minute)
   - Click "New Incident"
   - Fill form with realistic data
   - Submit and watch auto-assignment

3. **Show Assignment Logic** (30 seconds)
   - View incident details
   - Explain nearest-available selection
   - Show distance and ETA calculations

4. **Update Status** (30 seconds)
   - Select incident
   - Change status through lifecycle
   - Show real-time updates

5. **Show Audit Trail** (30 seconds)
   - Open audit log
   - Demonstrate complete accountability
   - Explain transparency

## Customization

### Change Refresh Interval

In `app.js`:
```javascript
const REFRESH_INTERVAL = 3000; // milliseconds
```

### Change Map Center

In `map.js`:
```javascript
const KATHMANDU_CENTER = [27.7172, 85.3240];
const DEFAULT_ZOOM = 12;
```

### Modify Colors

In `styles.css`:
```css
:root {
    --primary-color: #2563eb;
    --severity-critical: #dc2626;
    /* ... */
}
```

## Browser Compatibility

Tested and working on:
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Edge 90+
- ✅ Safari 14+

## Troubleshooting

**Map not loading:**
- Check internet connection (OpenStreetMap tiles require internet)
- Verify Leaflet CDN is accessible
- Check browser console for errors

**Data not loading:**
- Ensure backend is running on port 8000
- Check CORS is enabled in backend
- Verify API_BASE_URL in app.js

**Real-time updates not working:**
- Check browser console for errors
- Verify backend is responding
- Check network tab for failed requests

## Production Considerations

For production deployment:

1. **Build Process**: Add minification and bundling
2. **Environment Variables**: Externalize API_BASE_URL
3. **Authentication**: Add JWT token handling
4. **Error Handling**: Implement toast notifications
5. **Offline Support**: Add service worker
6. **Performance**: Implement virtual scrolling for large lists
7. **Accessibility**: Add ARIA labels and keyboard navigation

## What This Demonstrates

✅ **Professional UI** suitable for government control rooms

✅ **Real-time coordination** with auto-refresh

✅ **Geographic awareness** with interactive maps

✅ **Complete transparency** with audit trail

✅ **Simple operation** requiring minimal training

## What This Does NOT Do (Phase-1 Scope)

❌ User authentication (simplified for demo)
❌ Advanced filtering and search
❌ Historical analytics dashboards
❌ Mobile native apps
❌ Offline functionality
❌ Multi-language support

## Future Enhancements

**Phase-2 Additions:**
- User authentication and roles
- Advanced search and filtering
- Historical trend analysis
- Mobile-responsive improvements
- Push notifications

**Phase-3 Additions:**
- Real-time WebSocket updates
- Advanced analytics dashboards
- Report generation
- Integration with traffic cameras
- Mobile native applications

---

*This is a demonstration interface for stakeholder validation. All data is simulated.*
