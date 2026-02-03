"""
Data service for reading reservation data from Excel.
Abstracted to allow easy swap to database later.
"""
import pandas as pd
from pathlib import Path
from datetime import date
from typing import Optional

# Path to Excel file (relative to backend directory)
EXCEL_PATH = Path(__file__).parent.parent / "Sorteo inmuebles Secuencial Asignados.xlsx"

PROPERTIES = ["SantaCruz", "Cartagena", "Miravalle"]

PROPERTY_COLORS = {
    "SantaCruz": "#ff7043",
    "Cartagena": "#4db6ac", 
    "Miravalle": "#4fc3f7"
}


def load_reservations() -> pd.DataFrame:
    """Load and process reservations from Excel file."""
    df = pd.read_excel(
        EXCEL_PATH,
        header=2,
        usecols="F:G, L:N",
        sheet_name="Secuencial fija"
    )
    
    df["Llegada"] = pd.to_datetime(df["Llegada"], format="%d-%b-%Y", errors="coerce")
    df["Salida"] = pd.to_datetime(df["Salida"], format="%d-%b-%Y", errors="coerce")
    
    # Drop rows with invalid dates
    df.dropna(subset=["Llegada", "Salida"], inplace=True)
    
    # Rename columns to clean property names
    df.rename(columns={
        "SantaCruz": "SantaCruzTemp",
        "Cartagena": "CartagenaTemp",
        "Miravalle": "MiravalleTemp",
        "SantaCruz.1": "SantaCruz",
        "Cartagena.1": "Cartagena",
        "Miravalle.1": "Miravalle"
    }, inplace=True)
    
    # Drop temp columns if they exist
    temp_cols = ["SantaCruzTemp", "CartagenaTemp", "MiravalleTemp"]
    df.drop(columns=[c for c in temp_cols if c in df.columns], inplace=True, errors="ignore")
    
    return df


def get_all_reservations() -> list[dict]:
    """Get all reservations as a list of dicts for JSON serialization."""
    df = load_reservations()
    
    events = []
    for _, row in df.iterrows():
        start_date = row["Llegada"].strftime("%Y-%m-%d")
        end_date = row["Salida"].strftime("%Y-%m-%d")
        
        for prop in PROPERTIES:
            if pd.notna(row.get(prop)):
                events.append({
                    "id": f"{start_date}_{prop}",
                    "title": f"{prop}: {row[prop]}",
                    "property": prop,
                    "tenant": row[prop],
                    "start": start_date,
                    "end": end_date,
                    "color": PROPERTY_COLORS.get(prop, "#808080")
                })
    
    return events


def get_availability(target_date: date) -> dict:
    """Get current availability for a specific date."""
    df = load_reservations()
    target = pd.Timestamp(target_date)
    
    # Find reservations that span the target date
    current = df[(df["Llegada"] <= target) & (df["Salida"] >= target)]
    
    result = {
        "date": target_date.isoformat(),
        "properties": {}
    }
    
    for prop in PROPERTIES:
        prop_data = current[current[prop].notna()]
        if not prop_data.empty:
            row = prop_data.iloc[0]
            result["properties"][prop] = {
                "status": "occupied",
                "tenant": row[prop],
                "arrival": row["Llegada"].strftime("%Y-%m-%d"),
                "departure": row["Salida"].strftime("%Y-%m-%d")
            }
        else:
            result["properties"][prop] = {
                "status": "available",
                "tenant": None,
                "arrival": None,
                "departure": None
            }
    
    return result


def get_reservations_summary() -> str:
    """Get a text summary of all reservations for AI context."""
    df = load_reservations()
    
    lines = ["Reservations data:"]
    for _, row in df.iterrows():
        arrival = row["Llegada"].strftime("%Y-%m-%d")
        departure = row["Salida"].strftime("%Y-%m-%d")
        
        for prop in PROPERTIES:
            if pd.notna(row.get(prop)):
                lines.append(f"- {prop}: {row[prop]} from {arrival} to {departure}")
    
    return "\n".join(lines)
