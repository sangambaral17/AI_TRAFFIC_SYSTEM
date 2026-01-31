import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

try:
    print("Attempting to import CreateIncidentUseCase...")
    from application.use_cases.create_incident import CreateIncidentUseCase
    print("Success!")
except Exception as e:
    print(f"Failed: {e}")
    import traceback
    traceback.print_exc()
