
import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path("./backend")
sys.path.append(str(backend_path.resolve()))

try:
    from backend.data_service import get_all_reservations, load_reservations
    print("Attempting to load reservations...")
    df = load_reservations()
    print(f"Successfully loaded dataframe with {len(df)} rows")
    print(df.head())
    
    events = get_all_reservations()
    print(f"Generated {len(events)} events")
    if len(events) > 0:
        print("Sample event:", events[0])
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
