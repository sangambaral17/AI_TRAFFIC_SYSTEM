# Backend - Phase-1A Core

Production-grade backend for AI-Assisted Integrated Traffic Management System (AITMS).

## Architecture

This backend follows **Clean Architecture** principles with strict layer separation:

```
backend/
├── domain/              # Pure business logic (no dependencies)
│   ├── entities/        # Domain entities with business rules
│   └── value_objects/   # Immutable value objects
├── application/         # Use cases and orchestration
│   ├── use_cases/       # Application-specific business rules
│   └── services/        # Domain services
├── infrastructure/      # External concerns
│   ├── database/        # Database schema and migrations
│   └── repositories/    # Data access implementations
├── api/                 # HTTP interface
│   ├── routes/          # FastAPI routers
│   └── schemas/         # Request/response models
└── config/              # Configuration management
```

## Technology Stack

- **Python 3.12+**
- **FastAPI** - Modern async web framework
- **SQLAlchemy 2.0** - ORM with type safety
- **Alembic** - Database migrations
- **Pydantic** - Data validation
- **SQLite** (dev) / **PostgreSQL** (production)

## Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start development server
python main.py
```

## Development

- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/health

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html
```

## Design Principles

1. **Domain-Driven Design** - Rich domain models with business logic
2. **Dependency Inversion** - High-level modules don't depend on low-level modules
3. **Explicit State Machines** - All state transitions are validated
4. **Audit-First** - Every action is logged immutably
5. **Type Safety** - Comprehensive type hints throughout
6. **Testability** - All layers are independently testable
