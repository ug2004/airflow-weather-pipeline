# Quick Start Guide - Weather Data Pipeline

This guide will get you up and running in **15 minutes**!

## Prerequisites Check

Before starting, make sure you have:
- [ ] Docker and Docker Compose installed
- [ ] Python 3.8+ installed
- [ ] 4GB+ RAM available
- [ ] 10GB+ disk space
- [ ] Internet connection

---

## Step 1: Project Setup (2 minutes)

```bash
# Create project directory
mkdir airflow-weather-pipeline
cd airflow-weather-pipeline

# Create directory structure
mkdir -p dags logs plugins config data scripts tests

# Download project files
# (Copy all the provided files into their respective directories)
```

---

## Step 2: Get API Key (3 minutes)

1. Go to https://openweathermap.org/api
2. Click "Sign Up" and create a free account
3. Verify your email
4. Go to "API keys" section
5. Copy your API key

---

## Step 3: Configure Environment (2 minutes)

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Edit the .env file and add your API key
nano .env  # or use any text editor
```

**Minimum required changes in .env:**
```bash
OPENWEATHER_API_KEY=your_actual_api_key_here
```

---

## Step 4: Start Airflow (3 minutes)

```bash
# Start all services
docker-compose up -d

# Wait for services to be ready (about 1-2 minutes)
docker-compose ps

# Check logs if needed
docker-compose logs -f airflow-webserver
```

---

## Step 5: Initialize Database (1 minute)

```bash
# Run the initialization script
docker-compose exec airflow-webserver python /opt/airflow/scripts/init_db.py

# You should see success messages like:
# ✓ Database connection successful
# ✓ PostgreSQL connection created successfully
# ✓ Weather data table created successfully
```

---

## Step 6: Access Airflow UI (1 minute)

1. Open your browser: http://localhost:8080
2. Login with:
   - **Username**: `airflow`
   - **Password**: `airflow`

---

## Step 7: Test Connections (2 minutes)

```bash
# Test API and database connections
docker-compose exec airflow-webserver python /opt/airflow/scripts/test_connection.py

# You should see all tests pass:
# ✓ API connection successful
# ✓ Database connection successful
```

---

## Step 8: Run the Pipeline! (1 minute)

### Option A: Run from UI (Recommended)
1. In Airflow UI, find the DAG: `weather_data_pipeline`
2. Toggle the switch to **ON** (unpause the DAG)
3. Click the ▶️ play button to trigger the DAG
4. Watch the tasks turn green!

### Option B: Run from Command Line
```bash
# Trigger the DAG
docker-compose exec airflow-webserver airflow dags trigger weather_data_pipeline

# Check status
docker-compose exec airflow-webserver airflow dags list
```

---

## Verify It's Working

### Check the DAG Status
1. Go to Airflow UI → DAGs → `weather_data_pipeline`
2. You should see all tasks in green (success)

### Check the Database
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U airflow -d airflow

# Query the data
SELECT city, temperature, weather_description, timestamp 
FROM weather_data 
ORDER BY timestamp DESC 
LIMIT 5;

# Exit PostgreSQL
\q
```

### Check the Reports
```bash
# View generated reports
ls -lh data/reports/

# Read the latest report
cat data/reports/weather_report_*.txt
```

---

## Troubleshooting

### Problem: Port 8080 already in use
**Solution:**
```bash
# Find what's using port 8080
sudo lsof -i :8080

# Kill the process or change Airflow port in docker-compose.yml
```

### Problem: API returns 401 error
**Solution:**
- Check that your API key is correct in `.env`
- Make sure you verified your email on OpenWeatherMap
- Wait 10 minutes after creating the API key

### Problem: Database connection failed
**Solution:**
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Wait 10 seconds then try again
docker-compose exec airflow-webserver python /opt/airflow/scripts/test_connection.py
```

### Problem: Tasks are failing
**Solution:**
1. Check logs in Airflow UI (click on the task → View Log)
2. Or check from command line:
```bash
docker-compose logs -f airflow-scheduler
```

---

## What's Next?

Now that your pipeline is running:

1. **Explore the DAG Graph**
   - In Airflow UI, click on your DAG
   - Go to "Graph" view to see the task dependencies

2. **View Task Logs**
   - Click any task → "Log" to see detailed execution logs

3. **Check Data Quality**
   - Run queries in PostgreSQL to explore the data
   - Look at the generated reports

4. **Modify the Pipeline**
   - Add more cities in `.env` file
   - Change the schedule in `dags/weather_pipeline.py`
   - Add new transformation logic

5. **Learn More**
   - Read the full README.md
   - Check out Airflow documentation
   - Run the unit tests: `pytest tests/`

---

## Daily Usage

Once set up, your pipeline runs automatically every 6 hours!

```bash
# Start the pipeline (if stopped)
docker-compose up -d

# Stop the pipeline
docker-compose down

# View logs
docker-compose logs -f

# Access Airflow UI
http://localhost:8080

# Access PostgreSQL
docker-compose exec postgres psql -U airflow -d airflow
```

---

## Common Commands

```bash
# Trigger DAG manually
docker-compose exec airflow-webserver airflow dags trigger weather_data_pipeline

# List all DAGs
docker-compose exec airflow-webserver airflow dags list

# Test a specific task
docker-compose exec airflow-webserver airflow tasks test weather_data_pipeline fetch_weather_data 2024-01-28

# Clear task state (to re-run)
docker-compose exec airflow-webserver airflow tasks clear weather_data_pipeline

# View task logs
docker-compose exec airflow-webserver airflow tasks logs weather_data_pipeline fetch_weather_data 2024-01-28 1
```

---

## Success Checklist

- [ ] Airflow UI accessible at http://localhost:8080
- [ ] PostgreSQL running and accessible
- [ ] DAG appears in Airflow UI
- [ ] DAG can be triggered and runs successfully
- [ ] Data appears in PostgreSQL database
- [ ] Reports are generated in `data/reports/`

---

## Need Help?

1. Check the logs: `docker-compose logs -f`
2. Review the troubleshooting section above
3. Read the full README.md for detailed information
4. Check Airflow documentation: https://airflow.apache.org/docs/

---

**Congratulations! 🎉**

You now have a fully functional Airflow data pipeline!
