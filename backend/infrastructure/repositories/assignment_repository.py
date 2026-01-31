"""
Assignment Repository Implementation

Maps between Assignment domain entities and AssignmentModel database models.
"""
from typing import List, Optional
from sqlalchemy.orm import Session

from .interfaces import IAssignmentRepository
from infrastructure.database.models import AssignmentModel
from domain.entities.assignment import Assignment


class SqlAlchemyAssignmentRepository(IAssignmentRepository):
    """SQLAlchemy implementation of assignment repository."""
    
    def __init__(self, session: Session):
        """Initialize repository with database session."""
        self.session = session
    
    def _to_entity(self, model: AssignmentModel) -> Assignment:
        """Convert database model to domain entity."""
        return Assignment(
            id=model.id,
            incident_id=model.incident_id,
            resource_id=model.resource_id,
            assigned_at=model.assigned_at,
            arrived_at=model.arrived_at,
            completed_at=model.completed_at,
            distance_km=model.distance_km,
            estimated_time_min=model.estimated_time_min,
            actual_time_min=model.actual_time_min,
            created_by=model.created_by,
            updated_by=model.updated_by,
            version=model.version
        )
    
    def _to_model(self, entity: Assignment, model: Optional[AssignmentModel] = None) -> AssignmentModel:
        """Convert domain entity to database model."""
        if model is None:
            model = AssignmentModel()
        
        model.incident_id = entity.incident_id
        model.resource_id = entity.resource_id
        model.assigned_at = entity.assigned_at
        model.arrived_at = entity.arrived_at
        model.completed_at = entity.completed_at
        model.distance_km = entity.distance_km
        model.estimated_time_min = entity.estimated_time_min
        model.actual_time_min = entity.actual_time_min
        model.created_by = entity.created_by
        model.updated_by = entity.updated_by
        model.version = entity.version
        
        return model
    
    def create(self, assignment: Assignment) -> Assignment:
        """Create a new assignment."""
        model = self._to_model(assignment)
        self.session.add(model)
        self.session.flush()
        
        assignment.id = model.id
        return assignment
    
    def get_by_id(self, assignment_id: int) -> Optional[Assignment]:
        """Get assignment by ID."""
        model = self.session.query(AssignmentModel).filter(
            AssignmentModel.id == assignment_id
        ).first()
        
        return self._to_entity(model) if model else None
    
    def get_by_incident(self, incident_id: int) -> List[Assignment]:
        """Get all assignments for an incident."""
        models = self.session.query(AssignmentModel).filter(
            AssignmentModel.incident_id == incident_id
        ).order_by(AssignmentModel.assigned_at).all()
        
        return [self._to_entity(model) for model in models]
    
    def get_by_resource(self, resource_id: int) -> List[Assignment]:
        """Get all assignments for a resource."""
        models = self.session.query(AssignmentModel).filter(
            AssignmentModel.resource_id == resource_id
        ).order_by(AssignmentModel.assigned_at.desc()).all()
        
        return [self._to_entity(model) for model in models]
    
    def get_active_by_resource(self, resource_id: int) -> Optional[Assignment]:
        """Get active assignment for a resource (if any)."""
        model = self.session.query(AssignmentModel).filter(
            AssignmentModel.resource_id == resource_id,
            AssignmentModel.completed_at.is_(None)
        ).first()
        
        return self._to_entity(model) if model else None
    
    def update(self, assignment: Assignment) -> Assignment:
        """Update existing assignment."""
        model = self.session.query(AssignmentModel).filter(
            AssignmentModel.id == assignment.id
        ).first()
        
        if not model:
            raise ValueError(f"Assignment with ID {assignment.id} not found")
        
        # Optimistic locking check
        if model.version != assignment.version - 1:
            raise ValueError(
                f"Assignment has been modified by another process. "
                f"Expected version {assignment.version - 1}, found {model.version}"
            )
        
        self._to_model(assignment, model)
        self.session.flush()
        
        return assignment
    
    def delete(self, assignment_id: int) -> bool:
        """Delete assignment by ID."""
        result = self.session.query(AssignmentModel).filter(
            AssignmentModel.id == assignment_id
        ).delete()
        
        return result > 0
