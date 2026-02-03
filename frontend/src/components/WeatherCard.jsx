import React from 'react';
import { Cloud, Droplets, Wind, Thermometer } from 'lucide-react';
import './WeatherCard.css';

function WeatherCard({ weather }) {
  const getWeatherEmoji = (description) => {
    const desc = description.toLowerCase();
    if (desc.includes('clear')) return '☀️';
    if (desc.includes('cloud')) return '☁️';
    if (desc.includes('rain')) return '🌧️';
    if (desc.includes('snow')) return '❄️';
    if (desc.includes('thunder')) return '⛈️';
    return '🌤️';
  };

  const getComfortColor = (index) => {
    if (index >= 80) return '#4caf50';
    if (index >= 60) return '#8bc34a';
    if (index >= 40) return '#ff9800';
    return '#f44336';
  };

  return (
    <div className="weather-card">
      <div className="card-header">
        <h3>{weather.city}</h3>
        <span className="country-code">{weather.country}</span>
      </div>

      <div className="temperature-main">
        <span className="weather-emoji">{getWeatherEmoji(weather.weather_description)}</span>
        <span className="temp-value">{Math.round(weather.temperature)}°C</span>
      </div>

      <p className="weather-description">{weather.weather_description}</p>

      <div className="weather-details">
        <div className="detail-item">
          <Thermometer size={16} />
          <span>Feels like: {Math.round(weather.feels_like)}°C</span>
        </div>
        <div className="detail-item">
          <Droplets size={16} />
          <span>Humidity: {weather.humidity}%</span>
        </div>
        <div className="detail-item">
          <Wind size={16} />
          <span>Wind: {weather.wind_speed} m/s</span>
        </div>
        <div className="detail-item">
          <Cloud size={16} />
          <span>Clouds: {weather.clouds}%</span>
        </div>
      </div>

      <div className="comfort-indicator">
        <div className="comfort-bar">
          <div
            className="comfort-fill"
            style={{
              width: `${weather.comfort_index}%`,
              backgroundColor: getComfortColor(weather.comfort_index),
            }}
          ></div>
        </div>
        <span className="comfort-label">
          Comfort: {Math.round(weather.comfort_index)}%
          {weather.is_comfortable && ' ✓'}
        </span>
      </div>

      <div className="card-footer">
        <span className="timestamp">
          Updated: {new Date(weather.timestamp).toLocaleString()}
        </span>
      </div>
    </div>
  );
}

export default WeatherCard;
