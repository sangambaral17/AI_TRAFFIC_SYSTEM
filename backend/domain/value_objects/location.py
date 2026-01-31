"""
Domain Value Objects - Location

Immutable value object representing a geographic location.
"""
from dataclasses import dataclass
from typing import Optional
import math


@dataclass(frozen=True)
class Location:
    """
    Immutable geographic location value object.
    
    Attributes:
        latitude: Latitude in decimal degrees (-90 to 90)
        longitude: Longitude in decimal degrees (-180 to 180)
        address: Human-readable address string
    """
    latitude: float
    longitude: float
    address: str
    
    def __post_init__(self):
        """Validate location coordinates."""
        if not -90 <= self.latitude <= 90:
            raise ValueError(f"Invalid latitude: {self.latitude}. Must be between -90 and 90.")
        
        if not -180 <= self.longitude <= 180:
            raise ValueError(f"Invalid longitude: {self.longitude}. Must be between -180 and 180.")
        
        if not self.address or not self.address.strip():
            raise ValueError("Address cannot be empty.")
    
    def distance_to(self, other: 'Location') -> float:
        """
        Calculate distance to another location using Haversine formula.
        
        Args:
            other: Another Location instance
            
        Returns:
            Distance in kilometers
        """
        # Earth radius in kilometers
        R = 6371.0
        
        # Convert to radians
        lat1_rad = math.radians(self.latitude)
        lon1_rad = math.radians(self.longitude)
        lat2_rad = math.radians(other.latitude)
        lon2_rad = math.radians(other.longitude)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (math.sin(dlat / 2)**2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = R * c
        return round(distance, 2)
    
    def __str__(self) -> str:
        """String representation of location."""
        return f"{self.address} ({self.latitude}, {self.longitude})"
