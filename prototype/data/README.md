# Data Directory

This directory stores the SQLite database for the prototype.

## Contents

- `incidents.db` - SQLite database (auto-generated)

## Initialization

The database is automatically created when you run:

```bash
python ../backend/mock_data.py
```

## Database Schema

See `../backend/database.py` for complete schema definition.

### Tables

- **incidents** - Emergency incident records
- **resources** - Emergency response units
- **assignments** - Resource-to-incident assignments
- **audit_logs** - Complete action audit trail

## Reset Database

To reset and repopulate:

```bash
# Delete existing database
rm incidents.db

# Regenerate with mock data
python ../backend/mock_data.py
```

---

*This directory is gitignored. Database is generated locally.*
