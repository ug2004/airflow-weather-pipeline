"""Statistics endpoints."""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..models import WeatherData
from ..schemas import DashboardStats

router = APIRouter(prefix="/stats", tags=["statistics"])

@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get overall dashboard statistics."""
    # Get latest data for each city
    subquery = (
        db.query(
            WeatherData.city,
            func.max(WeatherData.timestamp).label('max_timestamp')
        )
        .group_by(WeatherData.city)
        .subquery()
    )
    
    latest_data = (
        db.query(WeatherData)
        .join(
            subquery,
            (WeatherData.city == subquery.c.city) &
            (WeatherData.timestamp == subquery.c.max_timestamp)
        )
        .all()
    )
    
    total_records = db.query(func.count(WeatherData.id)).scalar()
    cities_count = db.query(func.count(func.distinct(WeatherData.city))).scalar()
    
    if latest_data:
        avg_temp = sum(d.temperature for d in latest_data) / len(latest_data)
        comfortable = sum(1 for d in latest_data if d.is_comfortable)
        last_update = max(d.timestamp for d in latest_data)
    else:
        avg_temp = 0
        comfortable = 0
        last_update = datetime.now()
    
    return DashboardStats(
        total_records=total_records,
        cities_count=cities_count,
        avg_temperature=round(avg_temp, 2),
        comfortable_cities=comfortable,
        last_update=last_update
    )

@router.get("/trends")
def get_temperature_trends(
    city: str = Query(None),
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get temperature trends over time."""
    start_date = datetime.now() - timedelta(days=days)
    
    query = db.query(
        func.date(WeatherData.timestamp).label('date'),
        func.avg(WeatherData.temperature).label('avg_temp'),
        func.min(WeatherData.temperature).label('min_temp'),
        func.max(WeatherData.temperature).label('max_temp')
    ).filter(WeatherData.timestamp >= start_date)
    
    if city:
        query = query.filter(WeatherData.city.ilike(f"%{city}%"))
    
    trends = query.group_by(func.date(WeatherData.timestamp)).all()
    
    return [
        {
            "date": trend.date.isoformat(),
            "avg_temperature": round(trend.avg_temp, 2),
            "min_temperature": round(trend.min_temp, 2),
            "max_temperature": round(trend.max_temp, 2)
        }
        for trend in trends
    ]
