"""Weather data endpoints."""
from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..database import get_db
from ..models import WeatherData
from ..schemas import WeatherResponse, CityStats

router = APIRouter(prefix="/weather", tags=["weather"])

@router.get("/latest", response_model=List[WeatherResponse])
def get_latest_weather(
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get latest weather data for all cities."""
    # Get the most recent timestamp for each city
    subquery = (
        db.query(
            WeatherData.city,
            func.max(WeatherData.timestamp).label('max_timestamp')
        )
        .group_by(WeatherData.city)
        .subquery()
    )
    
    weather = (
        db.query(WeatherData)
        .join(
            subquery,
            (WeatherData.city == subquery.c.city) &
            (WeatherData.timestamp == subquery.c.max_timestamp)
        )
        .order_by(desc(WeatherData.timestamp))
        .limit(limit)
        .all()
    )
    
    return weather

@router.get("/city/{city_name}", response_model=List[WeatherResponse])
def get_city_weather(
    city_name: str,
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get weather history for a specific city."""
    start_date = datetime.now() - timedelta(days=days)
    
    weather = (
        db.query(WeatherData)
        .filter(
            WeatherData.city.ilike(f"%{city_name}%"),
            WeatherData.timestamp >= start_date
        )
        .order_by(desc(WeatherData.timestamp))
        .all()
    )
    
    if not weather:
        raise HTTPException(status_code=404, detail="City not found")
    
    return weather

@router.get("/cities", response_model=List[str])
def get_cities(db: Session = Depends(get_db)):
    """Get list of all cities with data."""
    cities = (
        db.query(WeatherData.city)
        .distinct()
        .order_by(WeatherData.city)
        .all()
    )
    
    return [city[0] for city in cities]

@router.get("/comparison", response_model=List[CityStats])
def get_city_comparison(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get comparison statistics for all cities."""
    start_date = datetime.now() - timedelta(days=days)
    
    stats = (
        db.query(
            WeatherData.city,
            func.avg(WeatherData.temperature).label('avg_temperature'),
            func.min(WeatherData.temperature).label('min_temperature'),
            func.max(WeatherData.temperature).label('max_temperature'),
            func.avg(WeatherData.humidity).label('avg_humidity'),
            func.count(WeatherData.id).label('record_count')
        )
        .filter(WeatherData.timestamp >= start_date)
        .group_by(WeatherData.city)
        .all()
    )
    
    return [
        CityStats(
            city=stat.city,
            avg_temperature=round(stat.avg_temperature, 2),
            min_temperature=round(stat.min_temperature, 2),
            max_temperature=round(stat.max_temperature, 2),
            avg_humidity=round(stat.avg_humidity, 2),
            record_count=stat.record_count
        )
        for stat in stats
    ]
