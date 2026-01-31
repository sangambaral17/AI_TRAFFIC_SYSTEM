"""
Unit tests for Location value object.

Tests coordinate validation, immutability, and distance calculation.
"""
import pytest
from domain.value_objects.location import Location


class TestLocationCreation:
    """Test Location value object creation and validation."""
    
    def test_create_valid_location(self):
        """Valid location should be created successfully."""
        location = Location(
            latitude=27.7172,
            longitude=85.3240,
            address="Ring Road, Koteshwor, Kathmandu"
        )
        
        assert location.latitude == 27.7172
        assert location.longitude == 85.3240
        assert location.address == "Ring Road, Koteshwor, Kathmandu"
    
    def test_latitude_min_boundary(self):
        """Latitude at minimum boundary (-90) should be valid."""
        location = Location(latitude=-90.0, longitude=0.0, address="South Pole")
        assert location.latitude == -90.0
    
    def test_latitude_max_boundary(self):
        """Latitude at maximum boundary (90) should be valid."""
        location = Location(latitude=90.0, longitude=0.0, address="North Pole")
        assert location.latitude == 90.0
    
    def test_longitude_min_boundary(self):
        """Longitude at minimum boundary (-180) should be valid."""
        location = Location(latitude=0.0, longitude=-180.0, address="International Date Line")
        assert location.longitude == -180.0
    
    def test_longitude_max_boundary(self):
        """Longitude at maximum boundary (180) should be valid."""
        location = Location(latitude=0.0, longitude=180.0, address="International Date Line")
        assert location.longitude == 180.0
    
    def test_latitude_below_min_raises_error(self):
        """Latitude below -90 should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid latitude"):
            Location(latitude=-90.1, longitude=0.0, address="Invalid")
    
    def test_latitude_above_max_raises_error(self):
        """Latitude above 90 should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid latitude"):
            Location(latitude=90.1, longitude=0.0, address="Invalid")
    
    def test_longitude_below_min_raises_error(self):
        """Longitude below -180 should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid longitude"):
            Location(latitude=0.0, longitude=-180.1, address="Invalid")
    
    def test_longitude_above_max_raises_error(self):
        """Longitude above 180 should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid longitude"):
            Location(latitude=0.0, longitude=180.1, address="Invalid")
    
    def test_empty_address_raises_error(self):
        """Empty address should raise ValueError."""
        with pytest.raises(ValueError, match="Address cannot be empty"):
            Location(latitude=0.0, longitude=0.0, address="")
    
    def test_whitespace_only_address_raises_error(self):
        """Whitespace-only address should raise ValueError."""
        with pytest.raises(ValueError, match="Address cannot be empty"):
            Location(latitude=0.0, longitude=0.0, address="   ")


class TestLocationImmutability:
    """Test that Location is immutable (frozen dataclass)."""
    
    def test_cannot_modify_latitude(self):
        """Attempting to modify latitude should raise error."""
        location = Location(latitude=27.7172, longitude=85.3240, address="Test")
        
        with pytest.raises(AttributeError):
            location.latitude = 30.0
    
    def test_cannot_modify_longitude(self):
        """Attempting to modify longitude should raise error."""
        location = Location(latitude=27.7172, longitude=85.3240, address="Test")
        
        with pytest.raises(AttributeError):
            location.longitude = 90.0
    
    def test_cannot_modify_address(self):
        """Attempting to modify address should raise error."""
        location = Location(latitude=27.7172, longitude=85.3240, address="Test")
        
        with pytest.raises(AttributeError):
            location.address = "New Address"


class TestLocationDistanceCalculation:
    """Test Haversine distance calculation."""
    
    def test_distance_to_same_location(self):
        """Distance to same location should be 0."""
        location = Location(latitude=27.7172, longitude=85.3240, address="Point A")
        distance = location.distance_to(location)
        
        assert distance == 0.0
    
    def test_distance_to_different_location(self):
        """Distance between two different locations should be positive."""
        kathmandu = Location(latitude=27.7172, longitude=85.3240, address="Kathmandu")
        pokhara = Location(latitude=28.2096, longitude=83.9856, address="Pokhara")
        
        distance = kathmandu.distance_to(pokhara)
        
        # Approximate distance Kathmandu to Pokhara is ~145 km
        assert 140 <= distance <= 150
    
    def test_distance_is_symmetric(self):
        """Distance from A to B should equal distance from B to A."""
        location_a = Location(latitude=27.7172, longitude=85.3240, address="A")
        location_b = Location(latitude=28.2096, longitude=83.9856, address="B")
        
        distance_ab = location_a.distance_to(location_b)
        distance_ba = location_b.distance_to(location_a)
        
        assert distance_ab == distance_ba
    
    def test_distance_equator_to_pole(self):
        """Distance from equator to pole should be approximately 10,000 km."""
        equator = Location(latitude=0.0, longitude=0.0, address="Equator")
        north_pole = Location(latitude=90.0, longitude=0.0, address="North Pole")
        
        distance = equator.distance_to(north_pole)
        
        # Quarter of Earth's circumference is ~10,000 km
        assert 9900 <= distance <= 10100
    
    def test_distance_across_date_line(self):
        """Distance calculation should work across international date line."""
        west = Location(latitude=0.0, longitude=-179.0, address="West")
        east = Location(latitude=0.0, longitude=179.0, address="East")
        
        distance = west.distance_to(east)
        
        # Should be small distance (2 degrees at equator ≈ 222 km)
        assert 200 <= distance <= 250
    
    def test_distance_precision(self):
        """Distance should be rounded to 2 decimal places."""
        location_a = Location(latitude=27.7172, longitude=85.3240, address="A")
        location_b = Location(latitude=27.7173, longitude=85.3241, address="B")
        
        distance = location_a.distance_to(location_b)
        
        # Check that result has at most 2 decimal places
        assert distance == round(distance, 2)


class TestLocationEquality:
    """Test Location equality comparison."""
    
    def test_same_coordinates_and_address_are_equal(self):
        """Locations with same coordinates and address should be equal."""
        location1 = Location(latitude=27.7172, longitude=85.3240, address="Test")
        location2 = Location(latitude=27.7172, longitude=85.3240, address="Test")
        
        assert location1 == location2
    
    def test_different_coordinates_are_not_equal(self):
        """Locations with different coordinates should not be equal."""
        location1 = Location(latitude=27.7172, longitude=85.3240, address="Test")
        location2 = Location(latitude=28.0, longitude=85.0, address="Test")
        
        assert location1 != location2
    
    def test_different_address_are_not_equal(self):
        """Locations with different addresses should not be equal."""
        location1 = Location(latitude=27.7172, longitude=85.3240, address="Address 1")
        location2 = Location(latitude=27.7172, longitude=85.3240, address="Address 2")
        
        assert location1 != location2
