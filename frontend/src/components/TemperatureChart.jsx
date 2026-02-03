import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

function TemperatureChart({ data }) {
  const formattedData = data.map((item) => ({
    ...item,
    date: new Date(item.date).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
    }),
  }));

  return (
    <ResponsiveContainer width="100%" height={400}>
      <LineChart data={formattedData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" />
        <YAxis label={{ value: 'Temperature (°C)', angle: -90, position: 'insideLeft' }} />
        <Tooltip />
        <Legend />
        <Line
          type="monotone"
          dataKey="avg_temperature"
          stroke="#2196F3"
          strokeWidth={2}
          name="Average"
        />
        <Line
          type="monotone"
          dataKey="max_temperature"
          stroke="#f44336"
          strokeWidth={2}
          name="Max"
        />
        <Line
          type="monotone"
          dataKey="min_temperature"
          stroke="#4caf50"
          strokeWidth={2}
          name="Min"
        />
      </LineChart>
    </ResponsiveContainer>
  );
}

export default TemperatureChart;
