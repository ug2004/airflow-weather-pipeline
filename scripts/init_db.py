"""
Database Initialization Script

This script sets up the PostgreSQL connection in Airflow
and creates necessary database structures.
"""

import os
import sys
from airflow import settings
from airflow.models import Connection
from sqlalchemy import create_engine, text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_postgres_connection():
    """
    Create PostgreSQL connection in Airflow metadata database.
    """
    try:
        session = settings.Session()
        
        # Check if connection already exists
        existing_conn = session.query(Connection).filter(
            Connection.conn_id == 'postgres_default'
        ).first()
        
        if existing_conn:
            logger.info("✓ PostgreSQL connection already exists")
            session.close()
            return
        
        # Get database credentials from environment
        postgres_user = os.getenv('POSTGRES_USER', 'airflow')
        postgres_password = os.getenv('POSTGRES_PASSWORD', 'airflow')
        postgres_host = os.getenv('POSTGRES_HOST', 'postgres')
        postgres_port = os.getenv('POSTGRES_PORT', '5432')
        postgres_db = os.getenv('POSTGRES_DB', 'airflow')
        
        # Create new connection
        new_conn = Connection(
            conn_id='postgres_default',
            conn_type='postgres',
            host=postgres_host,
            schema=postgres_db,
            login=postgres_user,
            password=postgres_password,
            port=postgres_port
        )
        
        session.add(new_conn)
        session.commit()
        session.close()
        
        logger.info("✓ PostgreSQL connection created successfully")
        
    except Exception as e:
        logger.error(f"✗ Error creating PostgreSQL connection: {str(e)}")
        raise


def test_database_connection():
    """
    Test the PostgreSQL database connection.
    """
    try:
        postgres_user = os.getenv('POSTGRES_USER', 'airflow')
        postgres_password = os.getenv('POSTGRES_PASSWORD', 'airflow')
        postgres_host = os.getenv('POSTGRES_HOST', 'postgres')
        postgres_port = os.getenv('POSTGRES_PORT', '5432')
        postgres_db = os.getenv('POSTGRES_DB', 'airflow')
        
        connection_string = f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
        engine = create_engine(connection_string)
        
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            logger.info(f"✓ Database connection successful")
            logger.info(f"  PostgreSQL version: {version}")
        
        engine.dispose()
        
    except Exception as e:
        logger.error(f"✗ Database connection failed: {str(e)}")
        raise


def create_weather_table():
    """
    Create the weather_data table if it doesn't exist.
    """
    try:
        postgres_user = os.getenv('POSTGRES_USER', 'airflow')
        postgres_password = os.getenv('POSTGRES_PASSWORD', 'airflow')
        postgres_host = os.getenv('POSTGRES_HOST', 'postgres')
        postgres_port = os.getenv('POSTGRES_PORT', '5432')
        postgres_db = os.getenv('POSTGRES_DB', 'airflow')
        
        connection_string = (
            f"postgresql+psycopg2://{postgres_user}:{postgres_password}"
            f"@{postgres_host}:{postgres_port}/{postgres_db}"
        )
        engine = create_engine(connection_string)

        create_table_sql = """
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

        CREATE INDEX IF NOT EXISTS idx_created_at
        ON weather_data(created_at);
        """

        # ✅ TRANSACTION-SAFE BLOCK
        with engine.begin() as connection:
            connection.execute(text(create_table_sql))

        logger.info("✓ Weather data table created successfully")
        engine.dispose()

    except Exception as e:
        logger.error(f"✗ Error creating weather table: {str(e)}")
        raise



def main():
    """
    Main initialization function.
    """
    logger.info("=" * 50)
    logger.info("Starting Database Initialization")
    logger.info("=" * 50)
    
    try:
        # Step 1: Test database connection
        logger.info("\n1. Testing database connection...")
        test_database_connection()
        
        # Step 2: Create Airflow connection
        logger.info("\n2. Creating Airflow connection...")
        create_postgres_connection()
        
        # Step 3: Create weather data table
        logger.info("\n3. Creating weather data table...")
        create_weather_table()
        
        logger.info("\n" + "=" * 50)
        logger.info("✓ Database initialization completed successfully!")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error("\n" + "=" * 50)
        logger.error("✗ Database initialization failed!")
        logger.error(f"Error: {str(e)}")
        logger.error("=" * 50)
        sys.exit(1)


if __name__ == "__main__":
    main()
