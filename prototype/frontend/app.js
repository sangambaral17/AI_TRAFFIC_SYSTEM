/**
 * AITMS Emergency Response Dashboard - Main Application Logic
 * 
 * Handles:
 * - Data fetching from backend API
 * - UI updates and interactions
 * - Modal management
 * - Real-time polling
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

const API_BASE_URL = 'http://localhost:8000/api';
const REFRESH_INTERVAL = 3000; // 3 seconds

// ============================================================================
// STATE
// ============================================================================

let refreshTimer = null;
let currentIncidents = [];
let currentResources = [];

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚨 AITMS Dashboard Initializing...');
    
    // Initialize UI
    initializeEventListeners();
    
    // Load initial data
    loadDashboardData();
    
    // Start auto-refresh
    startAutoRefresh();
    
    console.log('✓ Dashboard Ready');
});

// ============================================================================
// EVENT LISTENERS
// ============================================================================

function initializeEventListeners() {
    // Header buttons
    document.getElementById('newIncidentBtn').addEventListener('click', openNewIncidentModal);
    document.getElementById('refreshBtn').addEventListener('click', () => {
        loadDashboardData();
        showNotification('Dashboard refreshed', 'success');
    });
    document.getElementById('auditLogBtn').addEventListener('click', openAuditLogModal);
    
    // New Incident Modal
    document.getElementById('newIncidentForm').addEventListener('submit', handleNewIncident);
    document.getElementById('cancelIncidentBtn').addEventListener('click', closeNewIncidentModal);
    
    // Modal close buttons
    document.querySelectorAll('.close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal').classList.remove('active');
        });
    });
    
    // Close modals on outside click
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.remove('active');
            }
        });
    });
}

// ============================================================================
// DATA LOADING
// ============================================================================

async function loadDashboardData() {
    try {
        await Promise.all([
            loadStatistics(),
            loadIncidents(),
            loadResources()
        ]);
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showNotification('Failed to load data', 'error');
    }
}

async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/incidents/stats/summary`);
        const stats = await response.json();
        
        document.getElementById('activeIncidents').textContent = stats.active_incidents;
        document.getElementById('availableResources').textContent = stats.available_resources;
        document.getElementById('policeCount').textContent = stats.police_available;
        document.getElementById('ambulanceCount').textContent = stats.ambulance_available;
        document.getElementById('fireCount').textContent = stats.fire_available;
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

async function loadIncidents() {
    try {
        const response = await fetch(`${API_BASE_URL}/incidents`);
        const incidents = await response.json();
        
        currentIncidents = incidents;
        renderIncidentsList(incidents);
        
        // Update map
        if (window.updateIncidentsOnMap) {
            window.updateIncidentsOnMap(incidents);
        }
    } catch (error) {
        console.error('Error loading incidents:', error);
    }
}

async function loadResources() {
    try {
        const response = await fetch(`${API_BASE_URL}/resources`);
        const resources = await response.json();
        
        currentResources = resources;
        
        // Update map
        if (window.updateResourcesOnMap) {
            window.updateResourcesOnMap(resources);
        }
    } catch (error) {
        console.error('Error loading resources:', error);
    }
}

// ============================================================================
// RENDERING
// ============================================================================

function renderIncidentsList(incidents) {
    const container = document.getElementById('incidentsList');
    
    // Filter to active incidents only
    const activeIncidents = incidents.filter(i => i.status !== 'resolved');
    
    if (activeIncidents.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">✓</div>
                <p>No active incidents</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = activeIncidents.map(incident => `
        <div class="incident-card severity-${incident.severity}" onclick="showIncidentDetails(${incident.id})">
            <div class="incident-header">
                <span class="incident-number">${incident.incident_number}</span>
                <span class="incident-type">${incident.type}</span>
            </div>
            <div class="incident-location">📍 ${incident.location_address}</div>
            <div class="incident-description">${incident.description}</div>
            <div class="incident-footer">
                <span class="incident-status status-${incident.status}">${formatStatus(incident.status)}</span>
                <span class="incident-time">${formatTime(incident.reported_at)}</span>
            </div>
        </div>
    `).join('');
}

// ============================================================================
// NEW INCIDENT
// ============================================================================

function openNewIncidentModal() {
    document.getElementById('newIncidentModal').classList.add('active');
}

function closeNewIncidentModal() {
    document.getElementById('newIncidentModal').classList.remove('active');
    document.getElementById('newIncidentForm').reset();
}

async function handleNewIncident(e) {
    e.preventDefault();
    
    const type = document.getElementById('incidentType').value;
    const severity = document.getElementById('incidentSeverity').value;
    const locationValue = document.getElementById('incidentLocation').value;
    const description = document.getElementById('incidentDescription').value;
    const reportedBy = document.getElementById('reportedBy').value || 'Dispatcher';
    
    // Parse location
    const [lat, lon] = locationValue.split(',').map(Number);
    const locationText = document.getElementById('incidentLocation').selectedOptions[0].text;
    
    const incidentData = {
        type,
        severity,
        location_address: locationText,
        location_lat: lat,
        location_lon: lon,
        description,
        reported_by: reportedBy
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/incidents`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(incidentData)
        });
        
        if (!response.ok) {
            throw new Error('Failed to create incident');
        }
        
        const result = await response.json();
        
        console.log('Incident created:', result);
        
        // Show success message with assignment details
        const assignmentCount = result.assignments.length;
        showNotification(
            `Incident ${result.incident.incident_number} created. ${assignmentCount} resources assigned.`,
            'success'
        );
        
        // Close modal and refresh
        closeNewIncidentModal();
        loadDashboardData();
        
        // Show incident details
        setTimeout(() => showIncidentDetails(result.incident.id), 500);
        
    } catch (error) {
        console.error('Error creating incident:', error);
        showNotification('Failed to create incident', 'error');
    }
}

// ============================================================================
// INCIDENT DETAILS
// ============================================================================

async function showIncidentDetails(incidentId) {
    try {
        const response = await fetch(`${API_BASE_URL}/incidents/${incidentId}`);
        const data = await response.json();
        
        const incident = data.incident;
        const assignments = data.assignments;
        
        document.getElementById('detailsIncidentNumber').textContent = incident.incident_number;
        
        const content = document.getElementById('incidentDetailsContent');
        content.innerHTML = `
            <div class="detail-row">
                <div class="detail-label">Type:</div>
                <div class="detail-value">${incident.type.toUpperCase()}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Severity:</div>
                <div class="detail-value">
                    <span class="incident-status severity-${incident.severity}">${incident.severity.toUpperCase()}</span>
                </div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Status:</div>
                <div class="detail-value">
                    <span class="incident-status status-${incident.status}">${formatStatus(incident.status)}</span>
                </div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Location:</div>
                <div class="detail-value">${incident.location_address}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Description:</div>
                <div class="detail-value">${incident.description}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Reported By:</div>
                <div class="detail-value">${incident.reported_by}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Reported At:</div>
                <div class="detail-value">${formatDateTime(incident.reported_at)}</div>
            </div>
            ${incident.resolved_at ? `
                <div class="detail-row">
                    <div class="detail-label">Resolved At:</div>
                    <div class="detail-value">${formatDateTime(incident.resolved_at)}</div>
                </div>
            ` : ''}
            
            <div class="assignments-list">
                <h3 style="margin-bottom: 1rem;">Assigned Resources</h3>
                ${assignments.length > 0 ? assignments.map(a => `
                    <div class="assignment-card">
                        <div class="assignment-header">
                            <span class="assignment-resource">${getResourceIcon(a.resource_type)} ${a.resource_name} (${a.resource_number})</span>
                            <span class="incident-status status-${a.resource_status}">${formatStatus(a.resource_status)}</span>
                        </div>
                        <div class="assignment-details">
                            Distance: ${a.distance_km} km • ETA: ${a.estimated_time_min} min
                        </div>
                    </div>
                `).join('') : '<p style="color: var(--text-secondary);">No resources assigned yet</p>'}
            </div>
            
            ${incident.status !== 'resolved' ? `
                <div style="margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid var(--border-color);">
                    <label style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Update Status:</label>
                    <select id="statusUpdate" class="form-control" style="width: 100%; padding: 0.5rem; border: 1px solid var(--border-color); border-radius: 0.375rem;">
                        <option value="">Select new status...</option>
                        ${incident.status !== 'assigned' ? '<option value="assigned">Assigned</option>' : ''}
                        ${incident.status !== 'responding' ? '<option value="responding">Responding</option>' : ''}
                        ${incident.status !== 'on_scene' ? '<option value="on_scene">On Scene</option>' : ''}
                        ${incident.status !== 'resolved' ? '<option value="resolved">Resolved</option>' : ''}
                    </select>
                    <button onclick="updateIncidentStatus(${incident.id})" class="btn btn-primary" style="margin-top: 1rem; width: 100%;">
                        Update Status
                    </button>
                </div>
            ` : ''}
        `;
        
        document.getElementById('incidentDetailsModal').classList.add('active');
        
    } catch (error) {
        console.error('Error loading incident details:', error);
        showNotification('Failed to load incident details', 'error');
    }
}

async function updateIncidentStatus(incidentId) {
    const newStatus = document.getElementById('statusUpdate').value;
    
    if (!newStatus) {
        showNotification('Please select a status', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/incidents/${incidentId}/status`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ status: newStatus })
        });
        
        if (!response.ok) {
            throw new Error('Failed to update status');
        }
        
        showNotification('Status updated successfully', 'success');
        document.getElementById('incidentDetailsModal').classList.remove('active');
        loadDashboardData();
        
    } catch (error) {
        console.error('Error updating status:', error);
        showNotification('Failed to update status', 'error');
    }
}

// ============================================================================
// AUDIT LOG
// ============================================================================

async function openAuditLogModal() {
    try {
        const response = await fetch(`${API_BASE_URL}/audit?limit=50`);
        const logs = await response.json();
        
        const content = document.getElementById('auditLogContent');
        
        if (logs.length === 0) {
            content.innerHTML = '<div class="empty-state"><p>No audit logs yet</p></div>';
        } else {
            content.innerHTML = logs.map(log => `
                <div class="audit-entry">
                    <div class="audit-header">
                        <span class="audit-action">${log.action.toUpperCase()} - ${log.entity_type}</span>
                        <span class="audit-timestamp">${formatDateTime(log.timestamp)}</span>
                    </div>
                    <div class="audit-details">
                        User: ${log.user} ${log.details ? `• ${log.details}` : ''}
                    </div>
                </div>
            `).join('');
        }
        
        document.getElementById('auditLogModal').classList.add('active');
        
    } catch (error) {
        console.error('Error loading audit logs:', error);
        showNotification('Failed to load audit logs', 'error');
    }
}

// ============================================================================
// AUTO-REFRESH
// ============================================================================

function startAutoRefresh() {
    refreshTimer = setInterval(() => {
        loadDashboardData();
    }, REFRESH_INTERVAL);
}

function stopAutoRefresh() {
    if (refreshTimer) {
        clearInterval(refreshTimer);
        refreshTimer = null;
    }
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

function formatStatus(status) {
    return status.replace('_', ' ').toUpperCase();
}

function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = Math.floor((now - date) / 1000 / 60); // minutes
    
    if (diff < 1) return 'Just now';
    if (diff < 60) return `${diff}m ago`;
    if (diff < 1440) return `${Math.floor(diff / 60)}h ago`;
    return date.toLocaleDateString();
}

function formatDateTime(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getResourceIcon(type) {
    const icons = {
        'police': '👮',
        'ambulance': '🚑',
        'fire': '🚒'
    };
    return icons[type] || '🚨';
}

function showNotification(message, type = 'info') {
    // Simple console notification for now
    // In production, would show toast notification
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    // Could add a toast notification library here
}

// Make functions available globally for onclick handlers
window.showIncidentDetails = showIncidentDetails;
window.updateIncidentStatus = updateIncidentStatus;
