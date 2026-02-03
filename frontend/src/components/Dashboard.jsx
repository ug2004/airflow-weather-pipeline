import React, { useState, useEffect } from 'react';
import { weatherAPI, statsAPI } from '../services/api';
import WeatherCard from './WeatherCard';
import TemperatureChart from './TemperatureChart';
import StatsCards from './StatsCards';
import './Dashboard.css';

function Dashboard() {
  const [weatherData, setWeatherData] = useState([]);
  const [stats, setStats] = useState(null);
  const [trends, setTrends] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [weatherRes, statsRes, trendsRes] = await Promise.all([
        weatherAPI.getLatestWeather(),
        statsAPI.getDashboardStats(),
        statsAPI.getTemperatureTrends(null, 7),
      ]);

      setWeatherData(weatherRes.data);
      setStats(statsRes.data);
      setTrends(trendsRes.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch data. Please try again later.');
      console.error('Error fetching data:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading && !weatherData.length) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading weather data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <p>{error}</p>
        <button onClick={fetchData}>Retry</button>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>🌦️ Weather Data Pipeline Dashboard</h1>
        <p>Real-time weather monitoring from Airflow pipeline</p>
      </header>

      {stats && <StatsCards stats={stats} />}

      <section className="weather-section">
        <h2>Current Weather</h2>
        <div className="weather-grid">
          {weatherData.map((weather) => (
            <WeatherCard key={weather.id} weather={weather} />
          ))}
        </div>
      </section>

      <section className="chart-section">
        <h2>Temperature Trends (Last 7 Days)</h2>
        <TemperatureChart data={trends} />
      </section>
    </div>
  );
}

export default Dashboard;
