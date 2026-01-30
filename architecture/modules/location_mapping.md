# Location and Mapping Module

## Purpose

Provides geographic services including geocoding, routing, distance calculation, and map visualization for the AITMS platform.

## Responsibilities

- Convert addresses to coordinates (geocoding)
- Convert coordinates to addresses (reverse geocoding)
- Calculate distances between points
- Compute optimal routes
- Provide map tiles and visualization data
- Manage geographic boundaries and zones

## Key Features

### Geocoding
- Address to coordinate conversion
- Support for Nepal address formats
- Fuzzy matching for partial addresses
- Validation of geocoding results

### Routing
- Calculate shortest path between two points
- Estimate travel time based on distance
- Future: Real-time traffic consideration
- Multiple route alternatives

### Distance Calculation
- Haversine formula for straight-line distance
- Road network distance when available
- Batch distance matrix computation

### Map Visualization
- Interactive map display
- Incident markers with severity color coding
- Resource location markers
- Route visualization

## Interfaces

**Geocode Address**
```
POST /api/location/geocode
{ "address": "string" }
→ { "coordinates": { "lat": number, "lon": number }, "confidence": number }
```

**Calculate Route**
```
POST /api/location/route
{ "origin": {lat, lon}, "destination": {lat, lon} }
→ { "distance": number, "duration": number, "path": [{lat, lon}] }
```

## Dependencies

- OpenStreetMap or Google Maps API
- Geographic database for Nepal
- Map tile server

## Phase-1 Scope

- Basic geocoding and reverse geocoding
- Straight-line distance calculation
- Simple map visualization
- Manual route display

## Future Enhancements

- Real-time traffic integration
- Advanced routing algorithms
- Custom map layers
- Offline map support

---

*Location services are critical for accurate incident positioning and resource assignment.*
