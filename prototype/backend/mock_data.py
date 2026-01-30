"""
Mock data generator for AITMS Phase-1 Prototype

Generates realistic Nepal-specific data for demonstration purposes.
All data is simulated - no real emergency services or incidents.
"""
import json
from datetime import datetime, timedelta
from database import get_connection, init_database
from crud import log_audit

# ============================================================================
# KATHMANDU VALLEY LOCATIONS
# ============================================================================

KATHMANDU_LOCATIONS = {
    'police_stations': [
        {
            'name': 'Kathmandu Metropolitan Police',
            'address': 'Naxal, Kathmandu',
            'lat': 27.7172,
            'lon': 85.3240,
            'contact': '+977-1-4412344'
        },
        {
            'name': 'Koteshwor Police Station',
            'address': 'Koteshwor, Kathmandu',
            'lat': 27.6767,
            'lon': 85.3475,
            'contact': '+977-1-4600123'
        },
        {
            'name': 'Balaju Police Station',
            'address': 'Balaju, Kathmandu',
            'lat': 27.7333,
            'lon': 85.3000,
            'contact': '+977-1-4350456'
        },
        {
            'name': 'Thamel Police Station',
            'address': 'Thamel, Kathmandu',
            'lat': 27.7151,
            'lon': 85.3109,
            'contact': '+977-1-4700789'
        },
        {
            'name': 'Maharajgunj Police Station',
            'address': 'Maharajgunj, Kathmandu',
            'lat': 27.7351,
            'lon': 85.3292,
            'contact': '+977-1-4371234'
        }
    ],
    'hospitals': [
        {
            'name': 'Bir Hospital',
            'address': 'Tundikhel, Kathmandu',
            'lat': 27.7046,
            'lon': 85.3136,
            'contact': '+977-1-4221119'
        },
        {
            'name': 'Patan Hospital',
            'address': 'Lagankhel, Lalitpur',
            'lat': 27.6731,
            'lon': 85.3261,
            'contact': '+977-1-5522266'
        },
        {
            'name': 'Teaching Hospital',
            'address': 'Maharajgunj, Kathmandu',
            'lat': 27.7351,
            'lon': 85.3292,
            'contact': '+977-1-4412303'
        }
    ],
    'fire_stations': [
        {
            'name': 'Kathmandu Fire Brigade HQ',
            'address': 'Babar Mahal, Kathmandu',
            'lat': 27.7172,
            'lon': 85.3240,
            'contact': '+977-1-4260452'
        },
        {
            'name': 'Balaju Fire Station',
            'address': 'Balaju, Kathmandu',
            'lat': 27.7333,
            'lon': 85.3000,
            'contact': '+977-1-4351234'
        }
    ],
    'incident_locations': [
        {'address': 'Ring Road, Koteshwor', 'lat': 27.6767, 'lon': 85.3475},
        {'address': 'Thamel Marg, Thamel', 'lat': 27.7151, 'lon': 85.3109},
        {'address': 'Chakrapath, Balaju', 'lat': 27.7333, 'lon': 85.3000},
        {'address': 'Tribhuvan University Road, Kirtipur', 'lat': 27.6783, 'lon': 85.2778},
        {'address': 'Arniko Highway, Bhaktapur', 'lat': 27.6710, 'lon': 85.4298},
        {'address': 'Prithvi Highway, Thankot', 'lat': 27.6944, 'lon': 85.2028},
        {'address': 'Maharajgunj Ring Road', 'lat': 27.7351, 'lon': 85.3292},
        {'address': 'Tripureshwor, Kathmandu', 'lat': 27.6939, 'lon': 85.3131},
    ]
}

# ============================================================================
# RESOURCE GENERATION
# ============================================================================

def generate_police_resources():
    """Generate police patrol units"""
    resources = []
    unit_number = 1
    
    for station in KATHMANDU_LOCATIONS['police_stations']:
        # Each station has 2-3 patrol units
        for i in range(2):
            resources.append({
                'resource_number': f'P-{unit_number:03d}',
                'type': 'police',
                'name': f'Police Unit {unit_number}',
                'station_name': station['name'],
                'station_lat': station['lat'],
                'station_lon': station['lon'],
                'current_lat': station['lat'],
                'current_lon': station['lon'],
                'status': 'available',
                'capabilities': json.dumps(['traffic_control', 'crowd_management', 'investigation']),
                'contact_number': station['contact']
            })
            unit_number += 1
    
    return resources

def generate_ambulance_resources():
    """Generate ambulance units"""
    resources = []
    unit_number = 1
    
    for hospital in KATHMANDU_LOCATIONS['hospitals']:
        # Each hospital has 1-2 ambulances
        for i in range(1 if unit_number > 3 else 2):
            resources.append({
                'resource_number': f'A-{unit_number:03d}',
                'type': 'ambulance',
                'name': f'Ambulance {unit_number}',
                'station_name': hospital['name'],
                'station_lat': hospital['lat'],
                'station_lon': hospital['lon'],
                'current_lat': hospital['lat'],
                'current_lon': hospital['lon'],
                'status': 'available',
                'capabilities': json.dumps(['basic_life_support', 'patient_transport']),
                'contact_number': hospital['contact']
            })
            unit_number += 1
    
    return resources

def generate_fire_resources():
    """Generate fire units"""
    resources = []
    unit_number = 1
    
    for station in KATHMANDU_LOCATIONS['fire_stations']:
        # Each station has 1-2 fire trucks
        for i in range(2):
            resources.append({
                'resource_number': f'F-{unit_number:03d}',
                'type': 'fire',
                'name': f'Fire Unit {unit_number}',
                'station_name': station['name'],
                'station_lat': station['lat'],
                'station_lon': station['lon'],
                'current_lat': station['lat'],
                'current_lon': station['lon'],
                'status': 'available',
                'capabilities': json.dumps(['fire_suppression', 'rescue', 'hazmat']),
                'contact_number': station['contact']
            })
            unit_number += 1
    
    return resources

# ============================================================================
# INCIDENT GENERATION
# ============================================================================

def generate_sample_incidents():
    """Generate sample historical and active incidents"""
    incidents = []
    locations = KATHMANDU_LOCATIONS['incident_locations']
    
    # Historical resolved incidents
    incidents.append({
        'type': 'accident',
        'severity': 'moderate',
        'status': 'resolved',
        'location_address': locations[0]['address'],
        'location_lat': locations[0]['lat'],
        'location_lon': locations[0]['lon'],
        'description': 'Two-vehicle collision, minor injuries reported',
        'reported_by': 'Traffic Police',
        'reported_at': (datetime.now() - timedelta(hours=3)).isoformat(),
        'resolved_at': (datetime.now() - timedelta(hours=2)).isoformat()
    })
    
    incidents.append({
        'type': 'medical',
        'severity': 'severe',
        'status': 'resolved',
        'location_address': locations[1]['address'],
        'location_lat': locations[1]['lat'],
        'location_lon': locations[1]['lon'],
        'description': 'Cardiac emergency, patient transported to hospital',
        'reported_by': 'Bystander',
        'reported_at': (datetime.now() - timedelta(hours=5)).isoformat(),
        'resolved_at': (datetime.now() - timedelta(hours=4)).isoformat()
    })
    
    # Active incident - on scene
    incidents.append({
        'type': 'fire',
        'severity': 'severe',
        'status': 'on_scene',
        'location_address': locations[2]['address'],
        'location_lat': locations[2]['lat'],
        'location_lon': locations[2]['lon'],
        'description': 'Building fire, 3rd floor, smoke visible',
        'reported_by': 'Resident',
        'reported_at': (datetime.now() - timedelta(minutes=25)).isoformat(),
        'resolved_at': None
    })
    
    # Active incident - responding
    incidents.append({
        'type': 'accident',
        'severity': 'severe',
        'status': 'responding',
        'location_address': locations[3]['address'],
        'location_lat': locations[3]['lat'],
        'location_lon': locations[3]['lon'],
        'description': 'Multi-vehicle accident, road blocked, injuries reported',
        'reported_by': 'Dispatcher',
        'reported_at': (datetime.now() - timedelta(minutes=10)).isoformat(),
        'resolved_at': None
    })
    
    # New incident - just reported
    incidents.append({
        'type': 'hazard',
        'severity': 'moderate',
        'status': 'reported',
        'location_address': locations[4]['address'],
        'location_lat': locations[4]['lat'],
        'location_lon': locations[4]['lon'],
        'description': 'Fallen tree blocking road, no injuries',
        'reported_by': 'Traffic Police',
        'reported_at': (datetime.now() - timedelta(minutes=2)).isoformat(),
        'resolved_at': None
    })
    
    return incidents

# ============================================================================
# DATABASE POPULATION
# ============================================================================

def populate_database():
    """Populate database with mock data"""
    print("Initializing database...")
    init_database()
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Generate and insert resources
    print("Generating emergency resources...")
    all_resources = (
        generate_police_resources() +
        generate_ambulance_resources() +
        generate_fire_resources()
    )
    
    for resource in all_resources:
        cursor.execute("""
            INSERT INTO resources (
                resource_number, type, name, station_name,
                station_lat, station_lon, current_lat, current_lon,
                status, capabilities, contact_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            resource['resource_number'],
            resource['type'],
            resource['name'],
            resource['station_name'],
            resource['station_lat'],
            resource['station_lon'],
            resource['current_lat'],
            resource['current_lon'],
            resource['status'],
            resource['capabilities'],
            resource['contact_number']
        ))
    
    print(f"  ✓ Created {len(all_resources)} emergency resources")
    print(f"    - Police units: {len([r for r in all_resources if r['type'] == 'police'])}")
    print(f"    - Ambulances: {len([r for r in all_resources if r['type'] == 'ambulance'])}")
    print(f"    - Fire units: {len([r for r in all_resources if r['type'] == 'fire'])}")
    
    # Generate and insert incidents
    print("\nGenerating sample incidents...")
    incidents = generate_sample_incidents()
    incident_count = 1
    
    for incident in incidents:
        incident_number = f"INC-{incident_count:04d}"
        cursor.execute("""
            INSERT INTO incidents (
                incident_number, type, severity, status,
                location_address, location_lat, location_lon,
                description, reported_by, reported_at, resolved_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            incident_number,
            incident['type'],
            incident['severity'],
            incident['status'],
            incident['location_address'],
            incident['location_lat'],
            incident['location_lon'],
            incident['description'],
            incident['reported_by'],
            incident['reported_at'],
            incident.get('resolved_at')
        ))
        incident_count += 1
    
    print(f"  ✓ Created {len(incidents)} sample incidents")
    
    conn.commit()
    
    # Log initialization
    log_audit(conn, "System", "initialize", "database", None, 
              "Database initialized with mock data")
    
    # Get database path before closing
    from database import DB_PATH
    
    conn.close()
    
    print("\n✓ Database populated successfully!")
    print(f"  Database location: {DB_PATH}")


if __name__ == "__main__":
    populate_database()
