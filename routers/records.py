from fastapi import APIRouter, HTTPException
from db.database import cursor, conn
from models.schemas import SaveRecord
import json

router = APIRouter()

@router.post("/records/save")
def save_record(record: SaveRecord):
    cursor.execute("""
        SELECT id FROM searches
        WHERE city = ? AND searched_at >= datetime('now', '-10 minutes')
        LIMIT 1
    """, (record.city,))

    if cursor.fetchone():
        return {"message": "Already saved recently"}

    # Convert forecast list to JSON string
    forecast_json = json.dumps([f.dict() for f in record.forecast]) if record.forecast else "[]"

    cursor.execute("""
        INSERT INTO searches (
            city, country, lat, lon, temp, feels_like,
            description, humidity, pressure, wind_speed, icon, forecast_json
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        record.city, record.country, record.lat, record.lon,
        record.temp, record.feels_like, record.description,
        record.humidity, record.pressure, record.wind_speed,
        record.icon, forecast_json
    ))
    conn.commit()
    return {"message": "Saved", "id": cursor.lastrowid}


@router.get("/records")
def get_records():
    cursor.execute("""
        SELECT * FROM searches
        ORDER BY searched_at DESC
    """)
    rows = cursor.fetchall()

    records = []
    for row in rows:
        # Parse forecast JSON
        try:
            forecast = json.loads(row[12]) if row[12] else []
        except:
            forecast = []

        records.append({
            "id": row[0],
            "city": row[1],
            "name": row[1],  # alias for city
            "country": row[2],
            "lat": row[3],
            "lon": row[4],
            "temp": row[5],
            "feels_like": row[6],
            "description": row[7],
            "humidity": row[8],
            "pressure": row[9],
            "wind_speed": row[10],
            "icon": row[11],
            "forecast": forecast,
            "searched_at": row[13],
            "main": {
                "temp": row[5],
                "feels_like": row[6],
                "humidity": row[8],
                "pressure": row[9]
            },
            "wind": {
                "speed": row[10]
            },
            "weather": [{
                "description": row[7],
                "icon": row[11]
            }]
        })

    return records


@router.get("/records/{record_id}")
def get_record(record_id: int):
    cursor.execute("""
        SELECT * FROM searches WHERE id = ?
    """, (record_id,))

    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Record not found")

    # Parse forecast JSON
    try:
        forecast = json.loads(row[12]) if row[12] else []
    except:
        forecast = []

    return {
        "id": row[0],
        "city": row[1],
        "name": row[1],
        "country": row[2],
        "lat": row[3],
        "lon": row[4],
        "temp": row[5],
        "feels_like": row[6],
        "description": row[7],
        "humidity": row[8],
        "pressure": row[9],
        "wind_speed": row[10],
        "icon": row[11],
        "forecast": forecast,
        "searched_at": row[13],
        "coord": {
            "lat": row[3],
            "lon": row[4]
        },
        "main": {
            "temp": row[5],
            "feels_like": row[6],
            "humidity": row[8],
            "pressure": row[9]
        },
        "wind": {
            "speed": row[10]
        },
        "weather": [{
            "description": row[7],
            "icon": row[11]
        }],
        "sys": {
            "country": row[2]
        }
    }


@router.delete("/records/{record_id}")
def delete_record(record_id: int):
    cursor.execute("SELECT id FROM searches WHERE id = ?", (record_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Record not found")

    cursor.execute("DELETE FROM searches WHERE id = ?", (record_id,))
    conn.commit()

    return {"message": "Deleted successfully"}