"""
Resource Repository Implementation

Maps between Resource domain entities and ResourceModel database models.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
import json

from .interfaces import IResourceRepository
from infrastructure.database.models import ResourceModel
from domain.entities.resource import Resource
from domain.value_objects.location import Location
from domain.value_objects.status import ResourceStatus, ResourceType


class SqlAlchemyResourceRepository(IResourceRepository):
    """SQLAlchemy implementation of resource repository."""
    
    def __init__(self, session: Session):
        """Initialize repository with database session."""
        self.session = session
    
    def _to_entity(self, model: ResourceModel) -> Resource:
        """Convert database model to domain entity."""
        station_location = Location(
            latitude=model.station_lat,
            longitude=model.station_lon,
            address=model.station_name
        )
        
        current_location = Location(
            latitude=model.current_lat,
            longitude=model.current_lon,
            address=model.station_name  # Use station name as placeholder
        )
        
        # Deserialize capabilities from JSON string
        capabilities = None
        if model.capabilities:
            try:
                capabilities = json.loads(model.capabilities)
            except (json.JSONDecodeError, TypeError):
                # Fallback: treat as single capability
                capabilities = [model.capabilities]
        
        return Resource(
            id=model.id,
            resource_number=model.resource_number,
            type=ResourceType(model.type),
            name=model.name,
            status=ResourceStatus(model.status),
            station_location=station_location,
            current_location=current_location,
            capabilities=capabilities,
            contact_number=model.contact_number,
            created_at=model.created_at,
            updated_at=model.updated_at,
            created_by=model.created_by,
            updated_by=model.updated_by,
            version=model.version
        )
    
    def _to_model(self, entity: Resource, model: Optional[ResourceModel] = None) -> ResourceModel:
        """Convert domain entity to database model."""
        if model is None:
            model = ResourceModel()
        
        model.resource_number = entity.resource_number
        model.type = entity.type.value
        model.name = entity.name
        model.status = entity.status.value
        model.station_name = entity.station_location.address
        model.station_lat = entity.station_location.latitude
        model.station_lon = entity.station_location.longitude
        model.current_lat = entity.current_location.latitude
        model.current_lon = entity.current_location.longitude
        
        # Serialize capabilities to JSON string
        if entity.capabilities:
            model.capabilities = json.dumps(entity.capabilities)
        else:
            model.capabilities = None
            
        model.contact_number = entity.contact_number
        model.created_by = entity.created_by
        model.updated_by = entity.updated_by
        model.version = entity.version
        
        return model
    
    def create(self, resource: Resource) -> Resource:
        """Create a new resource."""
        # Generate resource number if not set
        if not resource.resource_number:
            count = self.session.query(func.count(ResourceModel.id)).scalar()
            prefix = resource.type.value[:3].upper()
            resource.resource_number = f"{prefix}-{count + 1:04d}"
        
        model = self._to_model(resource)
        self.session.add(model)
        self.session.flush()
        
        resource.id = model.id
        return resource
    
    def get_by_id(self, resource_id: int) -> Optional[Resource]:
        """Get resource by ID."""
        model = self.session.query(ResourceModel).filter(
            ResourceModel.id == resource_id
        ).first()
        
        return self._to_entity(model) if model else None
    
    def get_by_number(self, resource_number: str) -> Optional[Resource]:
        """Get resource by resource number."""
        model = self.session.query(ResourceModel).filter(
            ResourceModel.resource_number == resource_number
        ).first()
        
        return self._to_entity(model) if model else None
    
    def get_all(
        self,
        resource_type: Optional[ResourceType] = None,
        status: Optional[ResourceStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Resource]:
        """Get all resources with optional filtering."""
        query = self.session.query(ResourceModel)
        
        if resource_type:
            query = query.filter(ResourceModel.type == resource_type.value)
        
        if status:
            query = query.filter(ResourceModel.status == status.value)
        
        query = query.order_by(ResourceModel.type, ResourceModel.name)
        query = query.limit(limit).offset(offset)
        
        models = query.all()
        return [self._to_entity(model) for model in models]
    
    def update(self, resource: Resource) -> Resource:
        """Update existing resource."""
        model = self.session.query(ResourceModel).filter(
            ResourceModel.id == resource.id
        ).first()
        
        if not model:
            raise ValueError(f"Resource with ID {resource.id} not found")
        
        # Optimistic locking check
        if model.version != resource.version - 1:
            raise ValueError(
                f"Resource has been modified by another process. "
                f"Expected version {resource.version - 1}, found {model.version}"
            )
        
        self._to_model(resource, model)
        self.session.flush()
        
        return resource
    
    def delete(self, resource_id: int) -> bool:
        """Delete resource by ID."""
        result = self.session.query(ResourceModel).filter(
            ResourceModel.id == resource_id
        ).delete()
        
        return result > 0
    
    def count_by_type_and_status(
        self,
        resource_type: Optional[ResourceType] = None,
        status: Optional[ResourceStatus] = None
    ) -> int:
        """Count resources by type and status."""
        query = self.session.query(func.count(ResourceModel.id))
        
        if resource_type:
            query = query.filter(ResourceModel.type == resource_type.value)
        
        if status:
            query = query.filter(ResourceModel.status == status.value)
        
        return query.scalar()
