# Simulation Environment

This directory contains simulation scenarios, mock data generators, and testing tools for the AITMS platform.

## Purpose

Simulations enable:
- Testing system behavior without real emergencies
- Demonstrating capabilities to stakeholders
- Training users on the system
- Performance testing under load
- Validating algorithms and logic

## Contents

- **scenarios/** - Pre-defined incident scenarios
- **mock_data/** - Synthetic data generators
- **traffic_simulator/** - Traffic pattern simulation
- **evaluation/** - Performance measurement tools

## Scenario Types

### Single Incident Scenarios
- Road accident on Ring Road
- Fire emergency in commercial area
- Medical emergency in residential area
- Road hazard blocking traffic

### Multi-Incident Scenarios
- Multiple simultaneous accidents
- Coordinated emergency response
- Resource constraint situations
- Peak hour incident surge

### Stress Test Scenarios
- High incident volume
- Resource exhaustion
- Geographic clustering
- System performance limits

## Mock Data

### Incident Data
- Realistic incident descriptions
- Geographic distribution matching Kathmandu
- Temporal patterns (time of day, day of week)
- Severity distribution

### Resource Data
- Police stations and patrol units
- Ambulance services and vehicles
- Fire stations and equipment
- Realistic availability patterns

### Location Data
- Kathmandu Valley geography
- Major roads and intersections
- Landmarks and addresses
- Distance and routing data

## Usage

Simulations will be used for:
1. **Development Testing:** Validate features during development
2. **Stakeholder Demos:** Show system capabilities
3. **User Training:** Familiarize operators with interface
4. **Performance Testing:** Measure system limits
5. **Algorithm Validation:** Test optimization logic

---

*Simulation scenarios and tools will be developed alongside the prototype.*
