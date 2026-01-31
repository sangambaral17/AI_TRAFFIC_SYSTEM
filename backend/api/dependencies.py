"""
Dependency Injection Container

Provides dependency injection for repositories, use cases, and services.
Ensures proper lifecycle management and testability.
"""
from typing import Generator
from sqlalchemy.orm import Session

from ..infrastructure.database.database import get_db
from ..infrastructure.repositories.incident_repository import SqlAlchemyIncidentRepository
from ..infrastructure.repositories.resource_repository import SqlAlchemyResourceRepository
from ..infrastructure.repositories.assignment_repository import SqlAlchemyAssignmentRepository
from ..infrastructure.repositories.audit_event_repository import SqlAlchemyAuditEventRepository
from ..application.services.assignment_service import AssignmentService
from ..application.use_cases.create_incident import CreateIncidentUseCase
from ..application.use_cases.assign_resources import AssignResourcesUseCase
from ..application.use_cases.update_incident_status import UpdateIncidentStatusUseCase


# Repository Dependencies

def get_incident_repository(db: Session = None) -> SqlAlchemyIncidentRepository:
    """Get incident repository instance."""
    if db is None:
        raise ValueError("Database session is required")
    return SqlAlchemyIncidentRepository(db)


def get_resource_repository(db: Session = None) -> SqlAlchemyResourceRepository:
    """Get resource repository instance."""
    if db is None:
        raise ValueError("Database session is required")
    return SqlAlchemyResourceRepository(db)


def get_assignment_repository(db: Session = None) -> SqlAlchemyAssignmentRepository:
    """Get assignment repository instance."""
    if db is None:
        raise ValueError("Database session is required")
    return SqlAlchemyAssignmentRepository(db)


def get_audit_repository(db: Session = None) -> SqlAlchemyAuditEventRepository:
    """Get audit event repository instance."""
    if db is None:
        raise ValueError("Database session is required")
    return SqlAlchemyAuditEventRepository(db)


# Service Dependencies

def get_assignment_service() -> AssignmentService:
    """Get assignment service instance."""
    return AssignmentService()


# Use Case Dependencies

def get_create_incident_use_case(
    db: Session
) -> CreateIncidentUseCase:
    """Get create incident use case instance."""
    incident_repo = get_incident_repository(db)
    audit_repo = get_audit_repository(db)
    return CreateIncidentUseCase(incident_repo, audit_repo)


def get_assign_resources_use_case(
    db: Session
) -> AssignResourcesUseCase:
    """Get assign resources use case instance."""
    incident_repo = get_incident_repository(db)
    resource_repo = get_resource_repository(db)
    assignment_repo = get_assignment_repository(db)
    audit_repo = get_audit_repository(db)
    assignment_service = get_assignment_service()
    
    return AssignResourcesUseCase(
        incident_repo,
        resource_repo,
        assignment_repo,
        audit_repo,
        assignment_service
    )


def get_update_incident_status_use_case(
    db: Session
) -> UpdateIncidentStatusUseCase:
    """Get update incident status use case instance."""
    incident_repo = get_incident_repository(db)
    audit_repo = get_audit_repository(db)
    return UpdateIncidentStatusUseCase(incident_repo, audit_repo)
