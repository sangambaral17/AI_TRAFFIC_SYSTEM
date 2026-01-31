"""
Incident Repository Implementation

Maps between Incident domain entities and IncidentModel database models.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from .interfaces import IIncidentRepository
from infrastructure.database.models import IncidentModel
from domain.entities.incident import Incident
from domain.value_objects.location import Location
from domain.value_objects.status import IncidentStatus, IncidentType, Severity


class SqlAlchemyIncidentRepository(IIncidentRepository):
    """SQLAlchemy implementation of incident repository."""
    
    def __init__(self, session: Session):
        """
        Initialize repository with database session.
        
        Args:
            session: SQLAlchemy session
        """
        self.session = session
    
    def _to_entity(self, model: IncidentModel) -> Incident:
        """
        Convert database model to domain entity.
        
        Args:
            model: Database model
            
        Returns:
            Domain entity
        """
        location = Location(
            latitude=model.location_lat,
            longitude=model.location_lon,
            address=model.location_address
        )
        
        return Incident(
            id=model.id,
            incident_number=model.incident_number,
            type=IncidentType(model.type),
            severity=Severity(model.severity),
            status=IncidentStatus(model.status),
            location=location,
            description=model.description,
            reported_by=model.reported_by,
            reported_at=model.reported_at,
            resolved_at=model.resolved_at,
            created_at=model.created_at,
            updated_at=model.updated_at,
            created_by=model.created_by,
            updated_by=model.updated_by,
            version=model.version
        )
    
    def _to_model(self, entity: Incident, model: Optional[IncidentModel] = None) -> IncidentModel:
        """
        Convert domain entity to database model.
        
        Args:
            entity: Domain entity
            model: Existing model to update (optional)
            
        Returns:
            Database model
        """
        if model is None:
            model = IncidentModel()
        
        model.incident_number = entity.incident_number
        model.type = entity.type.value
        model.severity = entity.severity.value
        model.status = entity.status.value
        model.location_address = entity.location.address
        model.location_lat = entity.location.latitude
        model.location_lon = entity.location.longitude
        model.description = entity.description
        model.reported_by = entity.reported_by
        model.reported_at = entity.reported_at
        model.resolved_at = entity.resolved_at
        model.created_by = entity.created_by
        model.updated_by = entity.updated_by
        model.version = entity.version
        
        return model
    
    def create(self, incident: Incident) -> Incident:
        """Create a new incident."""
        # Generate incident number if not set
        if not incident.incident_number:
            count = self.session.query(func.count(IncidentModel.id)).scalar()
            incident.incident_number = f"INC-{count + 1:04d}"
        
        model = self._to_model(incident)
        self.session.add(model)
        self.session.flush()  # Get ID without committing
        
        incident.id = model.id
        return incident
    
    def get_by_id(self, incident_id: int) -> Optional[Incident]:
        """Get incident by ID."""
        model = self.session.query(IncidentModel).filter(
            IncidentModel.id == incident_id
        ).first()
        
        return self._to_entity(model) if model else None
    
    def get_by_number(self, incident_number: str) -> Optional[Incident]:
        """Get incident by incident number."""
        model = self.session.query(IncidentModel).filter(
            IncidentModel.incident_number == incident_number
        ).first()
        
        return self._to_entity(model) if model else None
    
    def get_all(
        self,
        status: Optional[IncidentStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Incident]:
        """Get all incidents with optional filtering."""
        query = self.session.query(IncidentModel)
        
        if status:
            query = query.filter(IncidentModel.status == status.value)
        
        query = query.order_by(IncidentModel.created_at.desc())
        query = query.limit(limit).offset(offset)
        
        models = query.all()
        return [self._to_entity(model) for model in models]
    
    def update(self, incident: Incident) -> Incident:
        """Update existing incident."""
        model = self.session.query(IncidentModel).filter(
            IncidentModel.id == incident.id
        ).first()
        
        if not model:
            raise ValueError(f"Incident with ID {incident.id} not found")
        
        # Optimistic locking check
        if model.version != incident.version - 1:
            raise ValueError(
                f"Incident has been modified by another process. "
                f"Expected version {incident.version - 1}, found {model.version}"
            )
        
        self._to_model(incident, model)
        self.session.flush()
        
        return incident
    
    def delete(self, incident_id: int) -> bool:
        """Delete incident by ID."""
        result = self.session.query(IncidentModel).filter(
            IncidentModel.id == incident_id
        ).delete()
        
        return result > 0
    
    def count_by_status(self, status: Optional[IncidentStatus] = None) -> int:
        """Count incidents by status."""
        query = self.session.query(func.count(IncidentModel.id))
        
        if status:
            query = query.filter(IncidentModel.status == status.value)
        
        return query.scalar()
