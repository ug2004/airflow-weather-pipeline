"""
Weather Data Pipeline DAG

This DAG demonstrates a complete ETL pipeline that:
1. Fetches weather data from OpenWeatherMap API
2. Validates and transforms the data
3. Stores it in PostgreSQL database
4. Generates daily summary reports
5. Sends email notifications

Schedule: Runs every 6 hours
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.operators.email import EmailOperator
from airflow.utils.dates import days_ago
import requests
import json
import os
import pandas as pd
from typing import List, Dict, Any


# Default arguments for the DAG
default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email': [os.getenv('ALERT_EMAIL', 'your_email@example.com')],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'retry_exponential_backoff': True,
    'max_retry_delay': timedelta(minutes=30),
}


def fetch_weather_data(**context):
    """
    Fetch weather data from OpenWeatherMap API for multiple cities.
    
    Returns:
        List of weather data dictionaries
    """
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key or api_key == 'your_api_key_here':
        raise ValueError("Please set OPENWEATHER_API_KEY in .env file")
    
    cities = os.getenv('WEATHER_CITIES', 'London,Paris,Tokyo').split(',')
    weather_data = []
    
    for city in cities:
        city = city.strip()
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Extract relevant information
            weather_info = {
                'city': data['name'],
                'country': data['sys']['country'],
                'temperature': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'temp_min': data['main']['temp_min'],
                'temp_max': data['main']['temp_max'],
                'pressure': data['main']['pressure'],
                'humidity': data['main']['humidity'],
                'weather_main': data['weather'][0]['main'],
                'weather_description': data['weather'][0]['description'],
                'wind_speed': data['wind']['speed'],
                'clouds': data['clouds']['all'],
                'timestamp': datetime.fromtimestamp(data['dt']).isoformat(),
                'fetched_at': datetime.now().isoformat()
            }
            
            weather_data.append(weather_info)
            print(f"✓ Fetched weather data for {city}: {weather_info['temperature']}°C")
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Error fetching data for {city}: {str(e)}")
            raise
    
    # Push data to XCom for next tasks
    context['task_instance'].xcom_push(key='weather_data', value=weather_data)
    print(f"Successfully fetched weather data for {len(weather_data)} cities")
    return weather_data


def validate_weather_data(**context):
    """
    Validate the fetched weather data for quality and completeness.
    
    Raises:
        ValueError: If data validation fails
    """
    weather_data = context['task_instance'].xcom_pull(
        task_ids='fetch_weather_data', 
        key='weather_data'
    )
    
    if not weather_data:
        raise ValueError("No weather data received from fetch task")
    
    required_fields = [
        'city', 'country', 'temperature', 'humidity', 
        'weather_main', 'timestamp'
    ]
    
    validation_errors = []
    
    for idx, record in enumerate(weather_data):
        # Check required fields
        missing_fields = [field for field in required_fields if field not in record]
        if missing_fields:
            validation_errors.append(f"Record {idx}: Missing fields {missing_fields}")
        
        # Validate temperature range (-100 to 60 Celsius)
        if 'temperature' in record:
            temp = record['temperature']
            if not -100 <= temp <= 60:
                validation_errors.append(f"Record {idx}: Invalid temperature {temp}°C")
        
        # Validate humidity (0-100%)
        if 'humidity' in record:
            humidity = record['humidity']
            if not 0 <= humidity <= 100:
                validation_errors.append(f"Record {idx}: Invalid humidity {humidity}%")
    
    if validation_errors:
        error_msg = "\n".join(validation_errors)
        raise ValueError(f"Data validation failed:\n{error_msg}")
    
    print(f"✓ Validation passed for {len(weather_data)} records")
    return True


def transform_weather_data(**context):
    """
    Transform and enrich the weather data.
    Adds computed fields and normalizes data.
    """
    weather_data = context['task_instance'].xcom_pull(
        task_ids='fetch_weather_data', 
        key='weather_data'
    )
    
    transformed_data = []
    
    for record in weather_data:
        # Add temperature category
        temp = record['temperature']
        if temp < 0:
            temp_category = 'Freezing'
        elif temp < 10:
            temp_category = 'Cold'
        elif temp < 20:
            temp_category = 'Mild'
        elif temp < 30:
            temp_category = 'Warm'
        else:
            temp_category = 'Hot'
        
        # Add comfort index (simplified)
        comfort_index = 100 - abs(22 - temp) * 3 - abs(50 - record['humidity']) * 0.5
        comfort_index = max(0, min(100, comfort_index))  # Clamp between 0-100
        
        # Create transformed record
        transformed_record = {
            **record,
            'temp_category': temp_category,
            'comfort_index': round(comfort_index, 2),
            'is_comfortable': comfort_index > 70,
            'processed_at': datetime.now().isoformat()
        }
        
        transformed_data.append(transformed_record)
    
    context['task_instance'].xcom_push(key='transformed_data', value=transformed_data)
    print(f"✓ Transformed {len(transformed_data)} records")
    return transformed_data


def load_to_database(**context):
    """
    Load transformed weather data into PostgreSQL database.
    """
    transformed_data = context['task_instance'].xcom_pull(
        task_ids='transform_weather_data', 
        key='transformed_data'
    )
    
    postgres_hook = PostgresHook(postgres_conn_id='postgres_default')
    
    # Prepare insert query
    insert_query = """
    INSERT INTO weather_data (
        city, country, temperature, feels_like, temp_min, temp_max,
        pressure, humidity, weather_main, weather_description,
        wind_speed, clouds, temp_category, comfort_index,
        is_comfortable, timestamp, fetched_at, processed_at
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    
    records_inserted = 0
    
    for record in transformed_data:
        try:
            postgres_hook.run(
                insert_query,
                parameters=(
                    record['city'],
                    record['country'],
                    record['temperature'],
                    record['feels_like'],
                    record['temp_min'],
                    record['temp_max'],
                    record['pressure'],
                    record['humidity'],
                    record['weather_main'],
                    record['weather_description'],
                    record['wind_speed'],
                    record['clouds'],
                    record['temp_category'],
                    record['comfort_index'],
                    record['is_comfortable'],
                    record['timestamp'],
                    record['fetched_at'],
                    record['processed_at']
                )
            )
            records_inserted += 1
        except Exception as e:
            print(f"✗ Error inserting record for {record['city']}: {str(e)}")
            raise
    
    print(f"✓ Successfully inserted {records_inserted} records into database")
    return records_inserted


def generate_summary_report(**context):
    """
    Generate a summary report of the weather data.
    """
    execution_date = context['execution_date'].strftime('%Y-%m-%d')
    
    postgres_hook = PostgresHook(postgres_conn_id='postgres_default')
    
    # Query for summary statistics
    summary_query = """
    SELECT 
        COUNT(*) as total_records,
        AVG(temperature) as avg_temperature,
        MIN(temperature) as min_temperature,
        MAX(temperature) as max_temperature,
        AVG(humidity) as avg_humidity,
        AVG(comfort_index) as avg_comfort_index,
        COUNT(CASE WHEN is_comfortable THEN 1 END) as comfortable_cities
    FROM weather_data
    WHERE DATE(timestamp) = CURRENT_DATE
    """
    
    summary_data = postgres_hook.get_first(summary_query)
    
    # Create report
    report = f"""
    ========================================
    WEATHER DATA PIPELINE - DAILY REPORT
    ========================================
    Date: {execution_date}
    
    Summary Statistics:
    ------------------
    Total Records: {summary_data[0]}
    Average Temperature: {summary_data[1]:.2f}°C
    Min Temperature: {summary_data[2]:.2f}°C
    Max Temperature: {summary_data[3]:.2f}°C
    Average Humidity: {summary_data[4]:.2f}%
    Average Comfort Index: {summary_data[5]:.2f}
    Comfortable Cities: {summary_data[6]} out of {summary_data[0]}
    
    Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    ========================================
    """
    
    # Save report to file
    report_dir = '/opt/airflow/data/reports'
    os.makedirs(report_dir, exist_ok=True)
    report_file = f"{report_dir}/weather_report_{execution_date}.txt"
    
    with open(report_file, 'w') as f:
        f.write(report)
    
    print(report)
    context['task_instance'].xcom_push(key='report', value=report)
    return report_file


# Define the DAG
with DAG(
    dag_id='weather_data_pipeline',
    default_args=default_args,
    description='ETL pipeline for weather data collection and analysis',
    schedule_interval='0 */6 * * *',  # Every 6 hours
    start_date=days_ago(1),
    catchup=False,
    tags=['weather', 'etl', 'intermediate'],
) as dag:
    
    # Task 1: Create database table if not exists
    create_table = PostgresOperator(
        task_id='create_table',
        postgres_conn_id='postgres_default',
        sql="""
        CREATE TABLE IF NOT EXISTS weather_data (
            id SERIAL PRIMARY KEY,
            city VARCHAR(100) NOT NULL,
            country VARCHAR(10),
            temperature FLOAT,
            feels_like FLOAT,
            temp_min FLOAT,
            temp_max FLOAT,
            pressure INTEGER,
            humidity INTEGER,
            weather_main VARCHAR(50),
            weather_description VARCHAR(200),
            wind_speed FLOAT,
            clouds INTEGER,
            temp_category VARCHAR(20),
            comfort_index FLOAT,
            is_comfortable BOOLEAN,
            timestamp TIMESTAMP,
            fetched_at TIMESTAMP,
            processed_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_city_timestamp 
        ON weather_data(city, timestamp);
        """
    )
    
    # Task 2: Fetch weather data from API
    fetch_data = PythonOperator(
        task_id='fetch_weather_data',
        python_callable=fetch_weather_data,
        provide_context=True,
    )
    
    # Task 3: Validate data quality
    validate_data = PythonOperator(
        task_id='validate_weather_data',
        python_callable=validate_weather_data,
        provide_context=True,
    )
    
    # Task 4: Transform and enrich data
    transform_data = PythonOperator(
        task_id='transform_weather_data',
        python_callable=transform_weather_data,
        provide_context=True,
    )
    
    # Task 5: Load data to database
    load_data = PythonOperator(
        task_id='load_to_database',
        python_callable=load_to_database,
        provide_context=True,
    )
    
    # Task 6: Generate summary report
    generate_report = PythonOperator(
        task_id='generate_summary_report',
        python_callable=generate_summary_report,
        provide_context=True,
    )
    
    # Task 7: Cleanup old data (keep last 30 days)
    cleanup_old_data = PostgresOperator(
        task_id='cleanup_old_data',
        postgres_conn_id='postgres_default',
        sql="""
        DELETE FROM weather_data 
        WHERE timestamp < CURRENT_DATE - INTERVAL '30 days';
        """
    )
    
    # Task 8: Success notification
    success_alert = BashOperator(
        task_id='success_notification',
        bash_command='echo "Weather pipeline completed successfully at $(date)"',
    )
    
    # Define task dependencies
    create_table >> fetch_data >> validate_data >> transform_data >> load_data
    load_data >> [generate_report, cleanup_old_data] >> success_alert
