"""
Test API and Database Connections

This script tests all external connections required by the pipeline.
"""

import os
import sys
import requests
from sqlalchemy import create_engine, text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_openweather_api():
    """
    Test OpenWeatherMap API connection and authentication.
    """
    logger.info("\n" + "=" * 60)
    logger.info("Testing OpenWeatherMap API Connection")
    logger.info("=" * 60)
    
    api_key = os.getenv('OPENWEATHER_API_KEY')
    
    if not api_key or api_key == 'your_api_key_here':
        logger.error("✗ OPENWEATHER_API_KEY not set in environment")
        logger.info("  Get your API key from: https://openweathermap.org/api")
        return False
    
    try:
        # Test with a simple city query
        test_city = "London"
        url = f"http://api.openweathermap.org/data/2.5/weather?q={test_city}&appid={api_key}&units=metric"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        logger.info(f"✓ API connection successful")
        logger.info(f"  Test City: {data['name']}, {data['sys']['country']}")
        logger.info(f"  Temperature: {data['main']['temp']}°C")
        logger.info(f"  Weather: {data['weather'][0]['description']}")
        logger.info(f"  API Response Time: {response.elapsed.total_seconds():.2f}s")
        
        return True
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            logger.error("✗ Invalid API key")
            logger.info("  Please check your OPENWEATHER_API_KEY")
        else:
            logger.error(f"✗ HTTP Error: {e}")
        return False
        
    except requests.exceptions.RequestException as e:
        logger.error(f"✗ Connection Error: {str(e)}")
        return False
    
    except Exception as e:
        logger.error(f"✗ Unexpected Error: {str(e)}")
        return False


def test_postgres_connection():
    """
    Test PostgreSQL database connection.
    """
    logger.info("\n" + "=" * 60)
    logger.info("Testing PostgreSQL Database Connection")
    logger.info("=" * 60)
    
    try:
        postgres_user = os.getenv('POSTGRES_USER', 'airflow')
        postgres_password = os.getenv('POSTGRES_PASSWORD', 'airflow')
        postgres_host = os.getenv('POSTGRES_HOST', 'postgres')
        postgres_port = os.getenv('POSTGRES_PORT', '5432')
        postgres_db = os.getenv('POSTGRES_DB', 'airflow')
        
        logger.info(f"  Host: {postgres_host}:{postgres_port}")
        logger.info(f"  Database: {postgres_db}")
        logger.info(f"  User: {postgres_user}")
        
        connection_string = f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
        engine = create_engine(connection_string)
        
        with engine.connect() as connection:
            # Test basic query
            result = connection.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            
            # Check if weather_data table exists
            table_check = connection.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'weather_data'
                );
            """))
            table_exists = table_check.fetchone()[0]
            
            logger.info(f"✓ Database connection successful")
            logger.info(f"  PostgreSQL Version: {version.split(',')[0]}")
            logger.info(f"  Weather table exists: {table_exists}")
            
            if table_exists:
                # Count records
                count_result = connection.execute(text("SELECT COUNT(*) FROM weather_data;"))
                record_count = count_result.fetchone()[0]
                logger.info(f"  Records in weather_data: {record_count}")
        
        engine.dispose()
        return True
        
    except Exception as e:
        logger.error(f"✗ Database connection failed: {str(e)}")
        logger.info("\n  Troubleshooting tips:")
        logger.info("  1. Ensure PostgreSQL container is running")
        logger.info("  2. Check database credentials in .env file")
        logger.info("  3. Verify network connectivity")
        return False


def test_all_cities():
    """
    Test API connection for all configured cities.
    """
    logger.info("\n" + "=" * 60)
    logger.info("Testing All Configured Cities")
    logger.info("=" * 60)
    
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key or api_key == 'your_api_key_here':
        logger.error("✗ OPENWEATHER_API_KEY not set")
        return False
    
    cities = os.getenv('WEATHER_CITIES', 'London,Paris,Tokyo').split(',')
    successful = 0
    failed = 0
    
    for city in cities:
        city = city.strip()
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"✓ {city:15s} - {data['main']['temp']:6.1f}°C - {data['weather'][0]['description']}")
            successful += 1
            
        except Exception as e:
            logger.error(f"✗ {city:15s} - Failed: {str(e)[:50]}")
            failed += 1
    
    logger.info(f"\nResults: {successful} successful, {failed} failed")
    return failed == 0


def main():
    """
    Run all connection tests.
    """
    logger.info("\n" + "=" * 60)
    logger.info("WEATHER PIPELINE CONNECTION TESTS")
    logger.info("=" * 60)
    
    results = {
        'api': test_openweather_api(),
        'database': test_postgres_connection(),
        'all_cities': False
    }
    
    # Only test all cities if API test passed
    if results['api']:
        results['all_cities'] = test_all_cities()
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        logger.info(f"{test_name.replace('_', ' ').title():20s}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        logger.info("\n✓ All tests passed! You're ready to run the pipeline.")
        return 0
    else:
        logger.error("\n✗ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
