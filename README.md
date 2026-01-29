# Airflow Weather Data Pipeline Project

## Project Overview
This is an intermediate-level Apache Airflow project that demonstrates:
- ETL pipeline creation
- Task dependencies and scheduling
- Data validation and quality checks
- Database operations
- Email notifications
- Error handling and retries
- Monitoring and logging

**Pipeline Flow:**
1. Fetch weather data from OpenWeatherMap API
2. Validate and transform the data
3. Store data in PostgreSQL database
4. Generate daily summary reports
5. Send email notifications on success/failure

## Prerequisites
- Python 3.8+
- Docker & Docker Compose (for easy setup)
- Git
- Basic knowledge of SQL and Python

---

## Installation Guide

### Option 1: Docker Setup (Recommended for Beginners)

#### 1. Install Required Tools

**Ubuntu/Debian:**
```bash
# Update system
sudo apt-get update

# Install Docker
sudo apt-get install -y docker.io docker-compose

# Add your user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Install Python and pip
sudo apt-get install -y python3 python3-pip python3-venv
```

**macOS:**
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Docker Desktop from https://www.docker.com/products/docker-desktop
# Or via Homebrew
brew install --cask docker

# Install Python
brew install python
```

**Windows:**
- Install Docker Desktop from https://www.docker.com/products/docker-desktop
- Install Python from https://www.python.org/downloads/
- Install Git from https://git-scm.com/download/win

#### 2. Clone/Create Project Structure

```bash
# Create project directory
mkdir airflow-weather-pipeline
cd airflow-weather-pipeline

# Create necessary directories
mkdir -p dags logs plugins config data scripts tests
```

---

### Option 2: Virtual Environment Setup (For Production-like Setup)

```bash
# Create virtual environment
python3 -m venv airflow_venv
source airflow_venv/bin/activate  # On Windows: airflow_venv\Scripts\activate

# Install Apache Airflow
export AIRFLOW_HOME=$(pwd)
AIRFLOW_VERSION=2.8.1
PYTHON_VERSION="$(python --version | cut -d " " -f 2 | cut -d "." -f 1-2)"
CONSTRAINT_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"

pip install "apache-airflow==${AIRFLOW_VERSION}" --constraint "${CONSTRAINT_URL}"

# Install additional packages
pip install apache-airflow-providers-postgres
pip install apache-airflow-providers-http
pip install pandas
pip install requests
pip install psycopg2-binary
pip install python-dotenv
```

---

## Configuration

### 1. Create Environment File

Create a `.env` file in the project root:

```bash
# Airflow Configuration
AIRFLOW_UID=50000
AIRFLOW_IMAGE_NAME=apache/airflow:2.8.1
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__CORE__LOAD_EXAMPLES=False
AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION=True

# PostgreSQL Configuration
POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=airflow
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# API Configuration
OPENWEATHER_API_KEY=your_api_key_here
WEATHER_CITIES=London,Paris,Tokyo,New York,Sydney

# Email Configuration (Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
ALERT_EMAIL=your_email@gmail.com
```

### 2. Get OpenWeatherMap API Key

1. Go to https://openweathermap.org/api
2. Sign up for a free account
3. Navigate to API keys section
4. Copy your API key and add it to `.env` file

---

## Project Structure

```
airflow-weather-pipeline/
├── dags/                          # Airflow DAG definitions
│   ├── weather_pipeline.py        # Main DAG
│   └── config/
│       └── dag_config.py          # DAG configuration
├── plugins/                       # Custom Airflow plugins
│   └── operators/
│       └── weather_operator.py    # Custom operators
├── scripts/                       # Utility scripts
│   ├── init_db.py                # Database initialization
│   └── test_connection.py        # Connection testing
├── tests/                         # Unit tests
│   └── test_weather_dag.py
├── logs/                          # Airflow logs
├── config/                        # Configuration files
│   └── airflow.cfg               # Airflow configuration
├── data/                          # Data storage
├── docker-compose.yml            # Docker setup
├── Dockerfile                     # Custom Airflow image
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables
└── README.md                     # This file
```

---

## Running the Project

### Using Docker Compose

1. **Start Airflow:**
```bash
docker-compose up -d
```

2. **Check Status:**
```bash
docker-compose ps
```

3. **Access Airflow UI:**
- Open browser: http://localhost:8080
- Username: `airflow`
- Password: `airflow`

4. **Initialize Database:**
```bash
docker-compose exec airflow-webserver python /opt/airflow/scripts/init_db.py
```

5. **Enable DAG:**
- Go to Airflow UI
- Toggle the switch next to `weather_data_pipeline`

### Using Virtual Environment

1. **Initialize Airflow:**
```bash
airflow db init
```

2. **Create Admin User:**
```bash
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin
```

3. **Start Webserver (Terminal 1):**
```bash
airflow webserver --port 8080
```

4. **Start Scheduler (Terminal 2):**
```bash
airflow scheduler
```

5. **Access UI:**
- Open browser: http://localhost:8080
- Login with credentials created above

---

## Testing

### Test Individual Tasks

```bash
# Test task execution
airflow tasks test weather_data_pipeline fetch_weather_data 2024-01-28

# Test full DAG
airflow dags test weather_data_pipeline 2024-01-28
```

### Run Unit Tests

```bash
# With virtual environment
pytest tests/

# With Docker
docker-compose exec airflow-webserver pytest /opt/airflow/tests/
```

---

## Monitoring & Troubleshooting

### View Logs

**Docker:**
```bash
# Airflow logs
docker-compose logs -f airflow-scheduler

# Specific task logs
docker-compose exec airflow-webserver airflow tasks logs weather_data_pipeline fetch_weather_data 2024-01-28 1
```

**Virtual Environment:**
- Logs are in `logs/` directory
- Check Airflow UI > DAGs > Task Instance > Log

### Common Issues

**1. Port Already in Use:**
```bash
# Change port in docker-compose.yml or stop conflicting service
sudo lsof -i :8080
```

**2. Permission Issues:**
```bash
# Fix permissions
sudo chown -R $USER:$USER logs/ dags/ plugins/
```

**3. Database Connection Failed:**
- Verify PostgreSQL is running
- Check credentials in `.env`
- Test connection with `scripts/test_connection.py`

**4. API Rate Limit:**
- Free OpenWeatherMap API has 60 calls/minute
- Reduce cities in `.env` if hitting limits

---

## Deployment to Production

### AWS EC2 Deployment

1. **Launch EC2 Instance:**
   - Choose Ubuntu 22.04 LTS
   - t2.medium or larger
   - Configure security groups (ports 8080, 5432)

2. **Install Dependencies:**
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
sudo apt-get update
sudo apt-get install docker.io docker-compose git
```

3. **Deploy Application:**
```bash
git clone your-repo
cd airflow-weather-pipeline
# Add production .env file
docker-compose up -d
```

4. **Set Up Reverse Proxy (Nginx):**
```bash
sudo apt-get install nginx
# Configure nginx for SSL and proxy
```

### Kubernetes Deployment

Use the official Airflow Helm chart:
```bash
helm repo add apache-airflow https://airflow.apache.org
helm install airflow apache-airflow/airflow
```

---

## Best Practices Implemented

1. **Error Handling:** Retries with exponential backoff
2. **Idempotency:** Tasks can be re-run safely
3. **Data Validation:** Check data quality before processing
4. **Monitoring:** Email alerts on failures
5. **Logging:** Comprehensive logging at each step
6. **Testing:** Unit tests for critical functions
7. **Documentation:** Inline comments and docstrings
8. **Security:** Credentials in environment variables

---

## Learning Resources

- Official Airflow Docs: https://airflow.apache.org/docs/
- Airflow Best Practices: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
- OpenWeatherMap API: https://openweathermap.org/api

---

## Next Steps

1. Extend the pipeline with more data sources
2. Add data visualization with Plotly/Dash
3. Implement data quality monitoring
4. Add machine learning predictions
5. Set up CI/CD pipeline
6. Configure auto-scaling for production

---

## Support

For issues or questions:
1. Check logs in Airflow UI
2. Review troubleshooting section
3. Check Airflow community: https://airflow.apache.org/community/

---

## License

MIT License - feel free to use for learning and projects.
