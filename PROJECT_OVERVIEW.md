# 🌦️ Complete Airflow Weather Data Pipeline Project

## Project Overview

This is a **production-ready, intermediate-level Apache Airflow project** that demonstrates real-world ETL pipeline development from scratch. The project fetches weather data from OpenWeatherMap API, processes it, stores it in PostgreSQL, and generates reports - all orchestrated by Apache Airflow.

---

## 📦 What's Included

### Core Files

1. **README.md** - Complete installation and setup guide
2. **QUICKSTART.md** - Get running in 15 minutes
3. **LEARNING_GUIDE.md** - Deep dive into Airflow concepts
4. **DEPLOYMENT.md** - Production deployment guide

### Configuration Files

5. **docker-compose.yml** - Docker setup for easy deployment
6. **requirements.txt** - Python dependencies
7. **.env.example** - Environment configuration template
8. **.gitignore** - Git ignore patterns
9. **Makefile** - Common commands and shortcuts

### Application Code

10. **dags/weather_pipeline.py** - Main DAG with 8 tasks
11. **scripts/init_db.py** - Database initialization
12. **scripts/test_connection.py** - Connection testing
13. **tests/test_weather_dag.py** - Unit tests

---

## 🎯 Learning Objectives Covered

### Airflow Concepts
✅ DAG (Directed Acyclic Graph) creation  
✅ Task dependencies and scheduling  
✅ Multiple operator types (Python, Postgres, Bash, Email)  
✅ XCom for inter-task communication  
✅ Error handling and automatic retries  
✅ Monitoring and logging  
✅ Testing DAGs  

### Data Engineering
✅ ETL pipeline design  
✅ API integration  
✅ Data validation and quality checks  
✅ Data transformation  
✅ Database operations  
✅ Report generation  

### DevOps & Deployment
✅ Docker containerization  
✅ PostgreSQL database setup  
✅ Environment configuration  
✅ Production deployment strategies  
✅ Monitoring and alerting  
✅ Backup and recovery  

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Airflow Webserver                     │
│               (UI on http://localhost:8080)             │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                   Airflow Scheduler                     │
│         (Triggers DAGs every 6 hours)                   │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│               Weather Data Pipeline DAG                  │
│  ┌──────────────────────────────────────────────────┐  │
│  │ 1. create_table                                  │  │
│  │ 2. fetch_weather_data ──► API Call              │  │
│  │ 3. validate_weather_data                         │  │
│  │ 4. transform_weather_data                        │  │
│  │ 5. load_to_database ──► PostgreSQL              │  │
│  │ 6. generate_summary_report                       │  │
│  │ 7. cleanup_old_data                              │  │
│  │ 8. success_notification                          │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┴────────────────┐
        │                                  │
        ▼                                  ▼
┌──────────────────┐              ┌──────────────┐
│ OpenWeatherMap   │              │  PostgreSQL  │
│      API         │              │   Database   │
└──────────────────┘              └──────────────┘
```

---

## 🚀 Quick Start

### Option 1: Using Make (Recommended)

```bash
# Clone/create project structure
mkdir airflow-weather-pipeline && cd airflow-weather-pipeline

# Copy all provided files to appropriate locations

# Setup and start
make setup
# Edit .env and add your API key
make start
make init-db
make test-connections
make trigger-dag

# Access UI at http://localhost:8080
```

### Option 2: Manual Setup

```bash
# Start services
docker-compose up -d

# Initialize database
docker-compose exec airflow-webserver python /opt/airflow/scripts/init_db.py

# Test connections
docker-compose exec airflow-webserver python /opt/airflow/scripts/test_connection.py

# Access UI at http://localhost:8080 (airflow/airflow)
```

---

## 📊 Pipeline Flow

```
┌─────────────────────────────────────────────────────────┐
│                    DAG Execution Flow                   │
└─────────────────────────────────────────────────────────┘

1. CREATE TABLE
   └─► Ensures database schema exists
       
2. FETCH WEATHER DATA
   └─► Calls OpenWeatherMap API for multiple cities
   └─► Returns: [{city, temp, humidity, ...}, ...]
       
3. VALIDATE DATA
   └─► Checks required fields
   └─► Validates ranges (temp: -100 to 60°C)
   └─► Raises error if validation fails
       
4. TRANSFORM DATA
   └─► Adds temperature category (Hot/Warm/Mild/Cold/Freezing)
   └─► Calculates comfort index (0-100)
   └─► Enriches with computed fields
       
5. LOAD TO DATABASE
   └─► Inserts data into PostgreSQL
   └─► Uses parameterized queries (SQL injection safe)
       
6. GENERATE REPORT & CLEANUP (Parallel)
   ├─► Creates daily summary report
   └─► Removes data older than 30 days
       
7. SUCCESS NOTIFICATION
   └─► Logs completion message
```

---

## 🎓 What You'll Learn

### Beginner Level
- What is Apache Airflow and why use it?
- How to create a simple DAG
- Understanding task dependencies
- Using the Airflow UI

### Intermediate Level (This Project)
- Building multi-task ETL pipelines
- Working with multiple operators
- Data validation and quality checks
- Database operations with Airflow
- Error handling and retries
- XCom for data passing
- Testing and debugging DAGs
- Docker deployment

### Advanced Concepts Covered
- Production deployment strategies
- Security best practices
- Monitoring and alerting
- High availability setup
- Kubernetes deployment

---

## 📁 File Structure

```
airflow-weather-pipeline/
├── README.md                      # Main documentation
├── QUICKSTART.md                  # 15-minute setup guide
├── LEARNING_GUIDE.md              # Detailed Airflow concepts
├── DEPLOYMENT.md                  # Production deployment
├── docker-compose.yml             # Docker orchestration
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore                     # Git ignore patterns
├── Makefile                       # Command shortcuts
│
├── dags/                          # Airflow DAGs
│   └── weather_pipeline.py        # Main pipeline (8 tasks)
│
├── scripts/                       # Utility scripts
│   ├── init_db.py                # Database initialization
│   └── test_connection.py        # Connection testing
│
├── tests/                         # Unit tests
│   └── test_weather_dag.py       # DAG tests (pytest)
│
├── logs/                          # Airflow logs (auto-created)
├── plugins/                       # Custom plugins (empty for now)
├── config/                        # Configuration files
└── data/                          # Data storage
    └── reports/                   # Generated reports
```

---

## 🛠️ Tools & Technologies

| Category | Technology | Purpose |
|----------|-----------|---------|
| **Orchestration** | Apache Airflow 2.8.1 | Workflow management |
| **Database** | PostgreSQL 13 | Data storage |
| **Containerization** | Docker & Docker Compose | Easy deployment |
| **API** | OpenWeatherMap API | Weather data source |
| **Language** | Python 3.8+ | DAG development |
| **Testing** | pytest | Unit testing |
| **Data Processing** | pandas | Data manipulation |

---

## 🎯 Key Features

### 1. Production-Ready
- ✅ Error handling with automatic retries
- ✅ Data validation and quality checks
- ✅ Idempotent operations (safe to re-run)
- ✅ Comprehensive logging
- ✅ Email notifications on failure
- ✅ Unit tests included

### 2. Easy to Understand
- ✅ Well-commented code
- ✅ Clear task naming
- ✅ Logical task flow
- ✅ Detailed documentation
- ✅ Step-by-step guides

### 3. Flexible & Extensible
- ✅ Configurable via environment variables
- ✅ Easy to add new cities
- ✅ Modular task design
- ✅ Can add new data sources
- ✅ Customizable schedule

### 4. Learning-Focused
- ✅ Multiple complexity levels covered
- ✅ Real-world use case
- ✅ Best practices demonstrated
- ✅ Common patterns shown
- ✅ Extensive documentation

---

## 📈 Monitoring & Observability

### Airflow UI Features
- **DAG View**: See all DAGs and their status
- **Graph View**: Visual task dependencies
- **Tree View**: Historical run timeline
- **Gantt Chart**: Task duration analysis
- **Task Logs**: Detailed execution logs
- **XCom Browser**: View inter-task data

### Metrics Available
- Task success/failure rates
- Task execution duration
- Queue wait time
- DAG run duration
- Database connection pool stats

---

## 🔒 Security Features

1. **Credentials Management**
   - API keys in environment variables
   - PostgreSQL credentials isolated
   - Fernet key for encryption

2. **Network Security**
   - Firewall rules configured
   - Database not exposed publicly
   - SSL/TLS for production

3. **Access Control**
   - Airflow RBAC enabled
   - User authentication required
   - Role-based permissions

---

## 📊 Sample Data

After running the pipeline, you'll have data like:

```
city        | temperature | humidity | weather     | comfort_index
------------|-------------|----------|-------------|---------------
London      | 15.5        | 75       | Clouds      | 78.5
Paris       | 18.2        | 65       | Clear       | 85.3
Tokyo       | 12.8        | 80       | Rain        | 72.1
New York    | 8.5         | 55       | Clear       | 68.9
Sydney      | 28.3        | 50       | Clear       | 88.7
```

---

## 🧪 Testing

### Unit Tests Included
```bash
# Run all tests
pytest tests/ -v

# Test coverage
pytest tests/ --cov=dags --cov-report=html
```

### Manual Testing
```bash
# Test individual task
airflow tasks test weather_data_pipeline fetch_weather_data 2024-01-28

# Test full DAG
airflow dags test weather_data_pipeline 2024-01-28
```

---

## 🚢 Deployment Options

1. **Development** (Docker Compose)
   - Quick setup
   - Local testing
   - Perfect for learning

2. **Cloud VM** (AWS EC2, GCP, Azure)
   - Single instance
   - Cost-effective
   - Easy to manage

3. **Kubernetes** (EKS, GKE, AKS)
   - Highly scalable
   - Auto-healing
   - Production-grade

---

## 📚 Documentation Structure

| Document | Purpose | Time to Read |
|----------|---------|--------------|
| README.md | Complete setup guide | 20 min |
| QUICKSTART.md | Get running fast | 15 min |
| LEARNING_GUIDE.md | Understand concepts | 45 min |
| DEPLOYMENT.md | Production deploy | 30 min |

---

## 🎓 Recommended Learning Path

### Week 1: Setup & Basics
- Day 1-2: Complete QUICKSTART.md
- Day 3-4: Read LEARNING_GUIDE.md (Core Concepts)
- Day 5-7: Experiment with the pipeline

### Week 2: Deep Dive
- Day 1-3: Read LEARNING_GUIDE.md (Advanced sections)
- Day 4-5: Modify the pipeline (add cities, change logic)
- Day 6-7: Write custom tasks

### Week 3: Production
- Day 1-3: Read DEPLOYMENT.md
- Day 4-5: Deploy to cloud
- Day 6-7: Set up monitoring

---

## 🆘 Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| Port 8080 in use | Change port in docker-compose.yml |
| API 401 error | Check API key in .env |
| Database connection failed | Restart postgres container |
| Tasks failing | Check logs in Airflow UI |
| Docker permission denied | Add user to docker group |

---

## 🎯 Success Criteria

After completing this project, you should be able to:

✅ Explain what Apache Airflow is and when to use it  
✅ Create a multi-task DAG with dependencies  
✅ Use different operator types  
✅ Pass data between tasks using XCom  
✅ Handle errors and configure retries  
✅ Deploy Airflow using Docker  
✅ Monitor DAG execution  
✅ Test and debug DAGs  
✅ Deploy to production  
✅ Follow best practices  

---

## 🔗 Additional Resources

- **Official Airflow Docs**: https://airflow.apache.org/docs/
- **Airflow GitHub**: https://github.com/apache/airflow
- **Community**: https://airflow.apache.org/community/
- **Best Practices**: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
- **API Docs**: https://openweathermap.org/api

---

## 📝 Next Steps After This Project

1. **Add More Features**
   - Historical data analysis
   - Data visualization dashboard
   - Machine learning predictions
   - Multiple data sources

2. **Optimize**
   - Parallel task execution
   - Caching strategies
   - Resource optimization
   - Performance tuning

3. **Scale Up**
   - Multiple workers
   - Kubernetes deployment
   - Auto-scaling
   - Multi-region deployment

4. **Advanced Topics**
   - Custom operators
   - Dynamic DAG generation
   - SubDAGs and TaskGroups
   - Sensors and triggers

---

## 🏆 Project Highlights

✨ **Comprehensive**: Covers installation to deployment  
✨ **Practical**: Real-world ETL pipeline  
✨ **Educational**: Detailed explanations and comments  
✨ **Production-Ready**: Includes error handling, testing, monitoring  
✨ **Flexible**: Easy to customize and extend  
✨ **Well-Documented**: Multiple guides for different needs  

---

## 📄 License

This project is provided for educational purposes. Feel free to use, modify, and distribute.

---

## 🙋 Support

If you get stuck:
1. Check the troubleshooting sections
2. Review the logs in Airflow UI
3. Read the relevant documentation
4. Check Airflow community forums

---

**Ready to become an Airflow expert? Let's get started! 🚀**

Choose your starting point:
- New to Airflow? → Start with **QUICKSTART.md**
- Want to understand concepts? → Read **LEARNING_GUIDE.md**
- Ready for production? → Follow **DEPLOYMENT.md**
