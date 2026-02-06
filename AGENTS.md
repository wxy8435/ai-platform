# AI Platform Development Guide

## Quick Commands

```bash
# Backend
cd backend
./run_tests.sh --all                    # All tests
pytest tests/test_providers.py -v       # Single file
pytest tests/test_providers.py::TestProviderCreate::test_create -v  # Single test
./run_tests.sh --coverage               # With coverage
ruff check app/                         # Linting

# Frontend
cd frontend
npm start                              # Dev server
npm run build                          # Production
```

## Code Style

### Python (FastAPI)
- **Imports**: stdlib → third-party → local
- **Naming**: snake_case (files/functions), PascalCase (classes), UPPER_SNAKE_CASE (constants)
- **DB**: Use SQLAlchemy AsyncSession with async/await
- **Dates**: SQLite = `func.strftime()`, PostgreSQL = `func.date_trunc()`
- **JSON**: Serialize dict to JSON string before DB storage

### TypeScript (React)
- **Imports**: react → antd → icons → api → types
- **Naming**: PascalCase (components), camelCase (functions/variables)
- **API**: Centralized in `services/` directory

## Critical Patterns

### Multi-Database Compatibility
```python
from app.config import get_settings
settings = get_settings()
_is_sqlite = settings.DATABASE_URL.startswith("sqlite")

def _get_day_group_expr(field):
    if _is_sqlite:
        return func.strftime('%Y-%m-%d', field)
    return func.date_trunc('day', field)
```

### JSON Field Storage (SQLite)
```python
import json

class Provider(Base):
    config_json = Column(Text, nullable=True)
    
    @property
    def config(self) -> dict:
        return json.loads(self.config_json) if self.config_json else {}
    
    @config.setter
    def config(self, value: dict):
        self.config_json = json.dumps(value) if value else None
```

### Pydantic v2
```python
class UsageResponse(BaseModel):
    model_config = {'protected_namespaces': ()}  # Required for model_id/model_name
    model_id: str
    model_name: str

# For inherited models
TokenUsageResponse.model_rebuild()
```

## Project Structure
```
ai_platform/
├── backend/
│   ├── app/
│   │   ├── routers/    # API endpoints
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/    # Pydantic schemas
│   │   └── core/       # Security, middleware, redis
│   └── tests/          # Pytest fixtures in conftest.py
└── frontend/
    └── src/
        ├── pages/      # Page components
        ├── services/   # API services
        └── components/ # Shared components
```

## Common Issues

| Error | Solution |
|-------|----------|
| `422 Unprocessable Entity` | Check Pydantic schema for required fields |
| `dict not supported` | Serialize to JSON string before DB insert |
| `no such function: date_trunc` | Use `func.strftime()` for SQLite |
| `model namespace conflict` | Add `model_config = {'protected_namespaces': ()}` |

## Testing Fixtures (conftest.py)
- `auth_client`: Authenticated test client
- `test_provider`, `test_model`, `test_user`: Pre-created test data
