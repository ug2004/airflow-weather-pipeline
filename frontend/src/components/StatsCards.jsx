import React from 'react';
import { Database, MapPin, Thermometer, CheckCircle } from 'lucide-react';
import './StatsCards.css';

function StatsCards({ stats }) {
  const cards = [
    {
      icon: <Database size={24} />,
      label: 'Total Records',
      value: stats.total_records.toLocaleString(),
      color: '#2196F3',
    },
    {
      icon: <MapPin size={24} />,
      label: 'Cities Monitored',
      value: stats.cities_count,
      color: '#4caf50',
    },
    {
      icon: <Thermometer size={24} />,
      label: 'Average Temperature',
      value: `${stats.avg_temperature.toFixed(1)}°C`,
      color: '#ff9800',
    },
    {
      icon: <CheckCircle size={24} />,
      label: 'Comfortable Cities',
      value: `${stats.comfortable_cities}/${stats.cities_count}`,
      color: '#9c27b0',
    },
  ];

  return (
    <div className="stats-container">
      {cards.map((card, index) => (
        <div key={index} className="stat-card" style={{ borderLeftColor: card.color }}>
          <div className="stat-icon" style={{ color: card.color }}>
            {card.icon}
          </div>
          <div className="stat-content">
            <p className="stat-label">{card.label}</p>
            <p className="stat-value">{card.value}</p>
          </div>
        </div>
      ))}
    </div>
  );
}

export default StatsCards;
