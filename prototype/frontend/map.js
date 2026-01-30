/**
 * AITMS Emergency Response Dashboard - Map Integration
 * 
 * Handles:
 * - Leaflet map initialization
 * - Incident markers
 * - Resource markers
 * - Interactive popups
 */

// ============================================================================
// MAP CONFIGURATION
// ============================================================================

let map = null;
let incidentMarkers = [];
let resourceMarkers = [];

// Kathmandu Valley center
const KATHMANDU_CENTER = [27.7172, 85.3240];
const DEFAULT_ZOOM = 12;

// Marker icons
const INCIDENT_ICONS = {
    accident: '🚗',
    fire: '🔥',
    medical: '🏥',
    hazard: '⚠️'
};

const RESOURCE_ICONS = {
    police: '👮',
    ambulance: '🚑',
    fire: '🚒'
};

const SEVERITY_COLORS = {
    minor: '#10b981',
    moderate: '#f59e0b',
    severe: '#f97316',
    critical: '#dc2626'
};

// ============================================================================
// MAP INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    initializeMap();
});

function initializeMap() {
    // Create map
    map = L.map('map').setView(KATHMANDU_CENTER, DEFAULT_ZOOM);

    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);

    console.log('✓ Map initialized');
}

// ============================================================================
// INCIDENT MARKERS
// ============================================================================

function updateIncidentsOnMap(incidents) {
    // Clear existing markers
    incidentMarkers.forEach(marker => map.removeLayer(marker));
    incidentMarkers = [];

    // Add new markers
    incidents.forEach(incident => {
        if (incident.status === 'resolved') return; // Skip resolved incidents

        const icon = createIncidentIcon(incident);
        const marker = L.marker([incident.location_lat, incident.location_lon], {
            icon: icon
        }).addTo(map);

        // Add popup
        const popupContent = createIncidentPopup(incident);
        marker.bindPopup(popupContent);

        // Click handler
        marker.on('click', () => {
            if (window.showIncidentDetails) {
                window.showIncidentDetails(incident.id);
            }
        });

        incidentMarkers.push(marker);
    });
}

function createIncidentIcon(incident) {
    const emoji = INCIDENT_ICONS[incident.type] || '🚨';
    const color = SEVERITY_COLORS[incident.severity] || '#3b82f6';

    return L.divIcon({
        className: 'custom-incident-marker',
        html: `
            <div style="
                background-color: ${color};
                width: 40px;
                height: 40px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                border: 3px solid white;
                box-shadow: 0 2px 8px rgba(0,0,0,0.3);
                cursor: pointer;
                animation: pulse 2s infinite;
            ">
                ${emoji}
            </div>
            <style>
                @keyframes pulse {
                    0%, 100% { transform: scale(1); }
                    50% { transform: scale(1.1); }
                }
            </style>
        `,
        iconSize: [40, 40],
        iconAnchor: [20, 20],
        popupAnchor: [0, -20]
    });
}

function createIncidentPopup(incident) {
    return `
        <div style="min-width: 200px;">
            <h3 style="margin: 0 0 8px 0; color: #1e40af; font-size: 14px; font-weight: 600;">
                ${incident.incident_number}
            </h3>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Type:</strong> ${incident.type.toUpperCase()}
            </div>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Severity:</strong> 
                <span style="
                    background-color: ${SEVERITY_COLORS[incident.severity]};
                    color: white;
                    padding: 2px 6px;
                    border-radius: 3px;
                    font-weight: 500;
                ">
                    ${incident.severity.toUpperCase()}
                </span>
            </div>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Status:</strong> ${incident.status.replace('_', ' ').toUpperCase()}
            </div>
            <div style="font-size: 12px; margin-bottom: 8px;">
                <strong>Location:</strong> ${incident.location_address}
            </div>
            <div style="font-size: 11px; color: #64748b; margin-bottom: 8px;">
                ${incident.description}
            </div>
            <button 
                onclick="window.showIncidentDetails(${incident.id})"
                style="
                    background-color: #2563eb;
                    color: white;
                    border: none;
                    padding: 6px 12px;
                    border-radius: 4px;
                    cursor: pointer;
                    font-size: 12px;
                    width: 100%;
                "
            >
                View Details
            </button>
        </div>
    `;
}

// ============================================================================
// RESOURCE MARKERS
// ============================================================================

function updateResourcesOnMap(resources) {
    // Clear existing markers
    resourceMarkers.forEach(marker => map.removeLayer(marker));
    resourceMarkers = [];

    // Add new markers
    resources.forEach(resource => {
        const icon = createResourceIcon(resource);
        const marker = L.marker([resource.current_lat, resource.current_lon], {
            icon: icon
        }).addTo(map);

        // Add popup
        const popupContent = createResourcePopup(resource);
        marker.bindPopup(popupContent);

        resourceMarkers.push(marker);
    });
}

function createResourceIcon(resource) {
    const emoji = RESOURCE_ICONS[resource.type] || '🚨';
    const isAvailable = resource.status === 'available';
    const color = isAvailable ? '#10b981' : '#94a3b8';

    return L.divIcon({
        className: 'custom-resource-marker',
        html: `
            <div style="
                background-color: ${color};
                width: 32px;
                height: 32px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 16px;
                border: 2px solid white;
                box-shadow: 0 1px 4px rgba(0,0,0,0.3);
                cursor: pointer;
                opacity: ${isAvailable ? '1' : '0.6'};
            ">
                ${emoji}
            </div>
        `,
        iconSize: [32, 32],
        iconAnchor: [16, 16],
        popupAnchor: [0, -16]
    });
}

function createResourcePopup(resource) {
    const statusColors = {
        available: '#10b981',
        assigned: '#8b5cf6',
        responding: '#f59e0b',
        on_scene: '#f97316',
        unavailable: '#64748b'
    };

    return `
        <div style="min-width: 180px;">
            <h3 style="margin: 0 0 8px 0; color: #1e40af; font-size: 14px; font-weight: 600;">
                ${resource.name}
            </h3>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>ID:</strong> ${resource.resource_number}
            </div>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Type:</strong> ${resource.type.toUpperCase()}
            </div>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Station:</strong> ${resource.station_name}
            </div>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Status:</strong> 
                <span style="
                    background-color: ${statusColors[resource.status] || '#64748b'};
                    color: white;
                    padding: 2px 6px;
                    border-radius: 3px;
                    font-weight: 500;
                ">
                    ${resource.status.replace('_', ' ').toUpperCase()}
                </span>
            </div>
            ${resource.contact_number ? `
                <div style="font-size: 11px; color: #64748b; margin-top: 8px;">
                    📞 ${resource.contact_number}
                </div>
            ` : ''}
        </div>
    `;
}

// ============================================================================
// MAP UTILITIES
// ============================================================================

function fitMapToMarkers() {
    if (incidentMarkers.length === 0 && resourceMarkers.length === 0) {
        map.setView(KATHMANDU_CENTER, DEFAULT_ZOOM);
        return;
    }

    const allMarkers = [...incidentMarkers, ...resourceMarkers];
    const group = L.featureGroup(allMarkers);
    map.fitBounds(group.getBounds().pad(0.1));
}

function centerMapOnIncident(lat, lon) {
    map.setView([lat, lon], 15);
}

// Export functions for use in app.js
window.updateIncidentsOnMap = updateIncidentsOnMap;
window.updateResourcesOnMap = updateResourcesOnMap;
window.fitMapToMarkers = fitMapToMarkers;
window.centerMapOnIncident = centerMapOnIncident;
