"""
Unit Tests for Weather Data Pipeline

Tests the core functionality of the weather pipeline DAG.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add dags directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'dags'))

from weather_pipeline import (
    fetch_weather_data,
    validate_weather_data,
    transform_weather_data,
    load_to_database,
    generate_summary_report
)


class TestFetchWeatherData:
    """Tests for weather data fetching"""
    
    @patch('weather_pipeline.requests.get')
    @patch.dict(os.environ, {'OPENWEATHER_API_KEY': 'test_key', 'WEATHER_CITIES': 'London'})
    def test_fetch_weather_data_success(self, mock_get):
        """Test successful weather data fetch"""
        # Mock API response
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'London',
            'sys': {'country': 'GB'},
            'main': {
                'temp': 15.5,
                'feels_like': 14.0,
                'temp_min': 13.0,
                'temp_max': 17.0,
                'pressure': 1013,
                'humidity': 75
            },
            'weather': [{'main': 'Clouds', 'description': 'overcast clouds'}],
            'wind': {'speed': 5.5},
            'clouds': {'all': 80},
            'dt': 1640000000
        }
        mock_get.return_value = mock_response
        
        # Mock context
        context = {
            'task_instance': Mock()
        }
        
        # Execute function
        result = fetch_weather_data(**context)
        
        # Assertions
        assert len(result) == 1
        assert result[0]['city'] == 'London'
        assert result[0]['temperature'] == 15.5
        assert result[0]['country'] == 'GB'
        context['task_instance'].xcom_push.assert_called_once()
    
    @patch.dict(os.environ, {'OPENWEATHER_API_KEY': 'your_api_key_here'})
    def test_fetch_weather_data_no_api_key(self):
        """Test error when API key is not set"""
        context = {'task_instance': Mock()}
        
        with pytest.raises(ValueError, match="Please set OPENWEATHER_API_KEY"):
            fetch_weather_data(**context)


class TestValidateWeatherData:
    """Tests for weather data validation"""
    
    def test_validate_weather_data_success(self):
        """Test successful data validation"""
        # Mock valid data
        valid_data = [
            {
                'city': 'London',
                'country': 'GB',
                'temperature': 15.5,
                'humidity': 75,
                'weather_main': 'Clouds',
                'timestamp': '2024-01-28T12:00:00'
            }
        ]
        
        # Mock context
        context = {
            'task_instance': Mock()
        }
        context['task_instance'].xcom_pull.return_value = valid_data
        
        # Should not raise exception
        result = validate_weather_data(**context)
        assert result is True
    
    def test_validate_weather_data_missing_fields(self):
        """Test validation failure for missing fields"""
        # Mock data with missing fields
        invalid_data = [
            {
                'city': 'London',
                'temperature': 15.5,
                # Missing required fields: country, humidity, weather_main, timestamp
            }
        ]
        
        context = {
            'task_instance': Mock()
        }
        context['task_instance'].xcom_pull.return_value = invalid_data
        
        with pytest.raises(ValueError, match="Data validation failed"):
            validate_weather_data(**context)
    
    def test_validate_weather_data_invalid_temperature(self):
        """Test validation failure for out-of-range temperature"""
        invalid_data = [
            {
                'city': 'Mars',
                'country': 'SP',
                'temperature': -150.0,  # Invalid temperature
                'humidity': 75,
                'weather_main': 'Extreme',
                'timestamp': '2024-01-28T12:00:00'
            }
        ]
        
        context = {
            'task_instance': Mock()
        }
        context['task_instance'].xcom_pull.return_value = invalid_data
        
        with pytest.raises(ValueError, match="Invalid temperature"):
            validate_weather_data(**context)
    
    def test_validate_weather_data_invalid_humidity(self):
        """Test validation failure for out-of-range humidity"""
        invalid_data = [
            {
                'city': 'Desert',
                'country': 'XX',
                'temperature': 40.0,
                'humidity': 150,  # Invalid humidity
                'weather_main': 'Clear',
                'timestamp': '2024-01-28T12:00:00'
            }
        ]
        
        context = {
            'task_instance': Mock()
        }
        context['task_instance'].xcom_pull.return_value = invalid_data
        
        with pytest.raises(ValueError, match="Invalid humidity"):
            validate_weather_data(**context)


class TestTransformWeatherData:
    """Tests for weather data transformation"""
    
    def test_transform_adds_computed_fields(self):
        """Test that transformation adds computed fields"""
        input_data = [
            {
                'city': 'London',
                'country': 'GB',
                'temperature': 22.0,
                'humidity': 50,
                'timestamp': '2024-01-28T12:00:00'
            }
        ]
        
        context = {
            'task_instance': Mock()
        }
        context['task_instance'].xcom_pull.return_value = input_data
        
        result = transform_weather_data(**context)
        
        assert len(result) == 1
        assert 'temp_category' in result[0]
        assert 'comfort_index' in result[0]
        assert 'is_comfortable' in result[0]
        assert 'processed_at' in result[0]
    
    def test_temperature_categories(self):
        """Test temperature categorization"""
        test_cases = [
            (-5.0, 'Freezing'),
            (5.0, 'Cold'),
            (15.0, 'Mild'),
            (25.0, 'Warm'),
            (35.0, 'Hot'),
        ]
        
        for temp, expected_category in test_cases:
            input_data = [{
                'city': 'Test',
                'country': 'XX',
                'temperature': temp,
                'humidity': 50,
                'timestamp': '2024-01-28T12:00:00'
            }]
            
            context = {'task_instance': Mock()}
            context['task_instance'].xcom_pull.return_value = input_data
            
            result = transform_weather_data(**context)
            assert result[0]['temp_category'] == expected_category
    
    def test_comfort_index_calculation(self):
        """Test comfort index calculation"""
        # Ideal conditions: ~22°C, ~50% humidity
        input_data = [{
            'city': 'Paradise',
            'country': 'XX',
            'temperature': 22.0,
            'humidity': 50,
            'timestamp': '2024-01-28T12:00:00'
        }]
        
        context = {'task_instance': Mock()}
        context['task_instance'].xcom_pull.return_value = input_data
        
        result = transform_weather_data(**context)
        
        # Should have high comfort index
        assert result[0]['comfort_index'] > 70
        assert result[0]['is_comfortable'] is True


class TestLoadToDatabase:
    """Tests for database loading"""
    
    @patch('weather_pipeline.PostgresHook')
    def test_load_to_database_success(self, mock_postgres_hook):
        """Test successful database loading"""
        transformed_data = [
            {
                'city': 'London',
                'country': 'GB',
                'temperature': 15.5,
                'feels_like': 14.0,
                'temp_min': 13.0,
                'temp_max': 17.0,
                'pressure': 1013,
                'humidity': 75,
                'weather_main': 'Clouds',
                'weather_description': 'overcast clouds',
                'wind_speed': 5.5,
                'clouds': 80,
                'temp_category': 'Mild',
                'comfort_index': 75.5,
                'is_comfortable': True,
                'timestamp': '2024-01-28T12:00:00',
                'fetched_at': '2024-01-28T12:01:00',
                'processed_at': '2024-01-28T12:02:00'
            }
        ]
        
        context = {'task_instance': Mock()}
        context['task_instance'].xcom_pull.return_value = transformed_data
        
        # Mock PostgresHook
        mock_hook_instance = Mock()
        mock_postgres_hook.return_value = mock_hook_instance
        
        result = load_to_database(**context)
        
        assert result == 1
        mock_hook_instance.run.assert_called_once()


class TestGenerateSummaryReport:
    """Tests for summary report generation"""
    
    @patch('weather_pipeline.PostgresHook')
    @patch('weather_pipeline.os.makedirs')
    @patch('builtins.open', create=True)
    def test_generate_summary_report(self, mock_open, mock_makedirs, mock_postgres_hook):
        """Test summary report generation"""
        # Mock database query result
        mock_hook_instance = Mock()
        mock_hook_instance.get_first.return_value = (5, 18.5, 12.0, 25.0, 65.0, 78.5, 4)
        mock_postgres_hook.return_value = mock_hook_instance
        
        context = {
            'task_instance': Mock(),
            'execution_date': datetime(2024, 1, 28)
        }
        
        result = generate_summary_report(**context)
        
        assert result is not None
        mock_makedirs.assert_called_once()
        context['task_instance'].xcom_push.assert_called_once()


# Integration test (requires actual database connection)
class TestIntegration:
    """Integration tests (skip if no database available)"""
    
    @pytest.mark.integration
    @pytest.mark.skip(reason="Requires actual database connection")
    def test_full_pipeline(self):
        """Test full pipeline execution"""
        # This would test the entire pipeline end-to-end
        # Only run when database is available
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
