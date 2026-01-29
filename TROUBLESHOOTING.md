# 🔧 Troubleshooting Guide

Common issues and solutions for the Airflow Weather Pipeline project.

---

## Installation Issues

### 1. Dependency Conflicts

**Problem:**
```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed.
apache-airflow-providers-http requires requests>=2.32.0, but you have requests 2.31.0
```

**Solution:**
The requirements.txt has been updated to use compatible versions. If you still see this:

```bash
# Option 1: Use the updated requirements.txt (already fixed)
pip install -r requirements.txt

# Option 2: Force upgrade requests
pip install --upgrade requests>=2.32.0

# Option 3: Fresh install
pip uninstall apache-airflow -y
pip install --no-cache-dir apache-airflow==2.8.1
pip install -r requirements.txt
```

**For Docker users** (recommended):
This is handled automatically. Just use:
```bash
docker-compose up -d --build
```

---

### 2. SQLAlchemy Version Conflicts

**Problem:**
```
ImportError: cannot import name 'declarative_base' from 'sqlalchemy.ext.declarative'
```

**Solution:**
```bash
# Ensure SQLAlchemy < 2.0
pip install "SQLAlchemy>=1.4.0,<2.0.0"
```

---

### 3. Port Already in Use

**Problem:**
```
Error starting userland proxy: listen tcp4 0.0.0.0:8080: bind: address already in use
```

**Solution:**

**Option A: Find and stop the conflicting process**
```bash
# Linux/Mac
sudo lsof -i :8080
sudo kill -9 <PID>

# Windows
netstat -ano | findstr :8080
taskkill /PID <PID> /F
```

**Option B: Change Airflow port**
Edit `docker-compose.yml`:
```yaml
airflow-webserver:
  ports:
    - "8081:8080"  # Change 8081 to any available port
```

---

### 4. Docker Permission Denied

**Problem:**
```
Got permission denied while trying to connect to the Docker daemon socket
```

**Solution:**
```bash
# Add your user to docker group
sudo usermod -aG docker $USER

# Apply changes
newgrp docker

# Or restart your session
logout
# Login again
```

---

### 5. Not Enough Memory

**Problem:**
```
WARNING!!!: Not enough memory available for Docker.
At least 4GB of memory required.
```

**Solution:**

**Docker Desktop:**
1. Open Docker Desktop → Settings → Resources
2. Increase Memory to at least 4GB
3. Click "Apply & Restart"

**Linux:**
```bash
# Check available memory
free -h

# If low, close other applications or increase swap
```

---

## API Issues

### 6. OpenWeatherMap API 401 Error

**Problem:**
```
HTTPError: 401 Client Error: Unauthorized for url
```

**Solutions:**

**a) API Key Not Set:**
```bash
# Check .env file
cat .env | grep OPENWEATHER_API_KEY

# Should show your actual key, not 'your_api_key_here'
```

**b) API Key Not Activated:**
- Wait 10-15 minutes after creating the key
- Check email for verification link
- Verify key is active in OpenWeatherMap dashboard

**c) API Key Format:**
```bash
# Correct format in .env:
OPENWEATHER_API_KEY=abc123def456  # No quotes, no spaces

# Incorrect:
OPENWEATHER_API_KEY="abc123"  # Remove quotes
OPENWEATHER_API_KEY = abc123  # Remove spaces around =
```

**d) Restart after changing .env:**
```bash
docker-compose down
docker-compose up -d
```

---

### 7. API Rate Limit Exceeded

**Problem:**
```
HTTPError: 429 Too Many Requests
```

**Solution:**
```bash
# Free tier: 60 calls/minute

# Reduce cities in .env:
WEATHER_CITIES=London,Paris  # Instead of 10 cities

# Or increase interval in DAG:
schedule_interval='0 */12 * * *'  # Every 12 hours instead of 6
```

---

## Database Issues

### 8. PostgreSQL Connection Failed

**Problem:**
```
OperationalError: could not connect to server: Connection refused
```

**Solutions:**

**a) Check if PostgreSQL is running:**
```bash
docker-compose ps postgres
# Should show "Up" status

# If not running:
docker-compose up -d postgres
```

**b) Check credentials:**
```bash
# View environment variables
docker-compose exec airflow-webserver env | grep POSTGRES

# Should match .env file
```

**c) Wait for PostgreSQL to be ready:**
```bash
# PostgreSQL needs 10-30 seconds to start
docker-compose logs postgres

# Look for: "database system is ready to accept connections"
```

**d) Reset PostgreSQL:**
```bash
docker-compose down -v  # Remove volumes
docker-compose up -d
```

---

### 9. Database Table Not Found

**Problem:**
```
psycopg2.errors.UndefinedTable: relation "weather_data" does not exist
```

**Solution:**
```bash
# Run database initialization
docker-compose exec airflow-webserver python /opt/airflow/scripts/init_db.py

# Or trigger the DAG (creates table automatically)
docker-compose exec airflow-webserver airflow dags trigger weather_data_pipeline
```

---

## Airflow Issues

### 10. Airflow UI Not Loading

**Problem:**
Browser shows "Connection refused" or "Site can't be reached"

**Solutions:**

**a) Check if webserver is running:**
```bash
docker-compose ps airflow-webserver
# Should show "Up" and "healthy"
```

**b) Wait for startup:**
```bash
# Webserver needs 30-60 seconds
docker-compose logs -f airflow-webserver

# Look for: "Listening at: http://0.0.0.0:8080"
```

**c) Check health:**
```bash
curl http://localhost:8080/health

# Should return: {"status": "healthy"}
```

---

### 11. DAG Not Appearing in UI

**Problem:**
DAG doesn't show up in Airflow UI

**Solutions:**

**a) Check DAG file location:**
```bash
# Must be in /opt/airflow/dags/ inside container
docker-compose exec airflow-webserver ls -la /opt/airflow/dags/

# Should show: weather_pipeline.py
```

**b) Check for syntax errors:**
```bash
# Test DAG parsing
docker-compose exec airflow-webserver python /opt/airflow/dags/weather_pipeline.py

# No output = good. Errors will show.
```

**c) Check scheduler logs:**
```bash
docker-compose logs airflow-scheduler | grep -i error
```

**d) Force DAG refresh:**
- In Airflow UI, click the refresh button
- Or restart scheduler:
```bash
docker-compose restart airflow-scheduler
```

---

### 12. Tasks Stuck in "Queued" State

**Problem:**
Tasks remain in queued state indefinitely

**Solutions:**

**a) Check scheduler:**
```bash
docker-compose ps airflow-scheduler
# Should be "Up" and "healthy"

# Check logs:
docker-compose logs airflow-scheduler
```

**b) Restart scheduler:**
```bash
docker-compose restart airflow-scheduler
```

**c) Check executor:**
```bash
# In .env, should be:
AIRFLOW__CORE__EXECUTOR=LocalExecutor
```

---

### 13. Tasks Failing Immediately

**Problem:**
Tasks fail instantly without running

**Solutions:**

**a) Check task logs:**
- In Airflow UI: Click task → View Log
- Look for the actual error message

**b) Common causes:**
- Missing environment variables
- Import errors in DAG
- Database connection issues
- API authentication problems

**c) Test task manually:**
```bash
# Test individual task
docker-compose exec airflow-webserver airflow tasks test weather_data_pipeline fetch_weather_data 2024-01-28
```

---

## Environment Issues

### 14. Environment Variables Not Working

**Problem:**
Code can't access environment variables from .env

**Solutions:**

**a) Restart containers after .env changes:**
```bash
docker-compose down
docker-compose up -d
```

**b) Verify variables are loaded:**
```bash
docker-compose exec airflow-webserver env | grep OPENWEATHER
```

**c) Check .env file format:**
```bash
# Correct:
API_KEY=value123

# Incorrect:
API_KEY = value123  # No spaces
API_KEY="value123"  # No quotes
export API_KEY=value123  # No export
```

---

### 15. Python Import Errors

**Problem:**
```
ModuleNotFoundError: No module named 'requests'
```

**Solutions:**

**a) Rebuild containers:**
```bash
docker-compose down
docker-compose up -d --build
```

**b) Install in running container:**
```bash
docker-compose exec airflow-webserver pip install requests
```

**c) Add to requirements.txt and rebuild:**
```bash
# Edit requirements.txt
docker-compose down
docker-compose up -d --build
```

---

## Performance Issues

### 16. Slow Task Execution

**Problem:**
Tasks take very long to run

**Solutions:**

**a) Check system resources:**
```bash
docker stats

# Look for high CPU/Memory usage
```

**b) Reduce parallelism:**
Edit `docker-compose.yml`:
```yaml
environment:
  AIRFLOW__CORE__PARALLELISM: 4  # Reduce from default
  AIRFLOW__CORE__MAX_ACTIVE_TASKS_PER_DAG: 2
```

**c) Optimize queries:**
- Add database indexes
- Reduce data volume
- Batch operations

---

## Testing Issues

### 17. Unit Tests Failing

**Problem:**
```
pytest tests/ -v
# Shows failures
```

**Solutions:**

**a) Install test dependencies:**
```bash
pip install pytest pytest-cov
```

**b) Check imports:**
```bash
# Tests need access to DAG code
export PYTHONPATH=/opt/airflow:$PYTHONPATH
pytest tests/
```

**c) Mock external dependencies:**
- Tests should mock API calls
- Tests should mock database connections
- Check test fixtures

---

## Cleanup Issues

### 18. Containers Won't Stop

**Problem:**
```
docker-compose down
# Takes forever or hangs
```

**Solutions:**

**a) Force stop:**
```bash
docker-compose down -t 1  # Timeout after 1 second
```

**b) Kill containers:**
```bash
docker kill $(docker ps -q)
```

**c) Remove everything:**
```bash
docker-compose down -v --remove-orphans
docker system prune -a --volumes
```

---

### 19. Disk Space Issues

**Problem:**
```
Error: No space left on device
```

**Solutions:**

**a) Clean Docker:**
```bash
# Remove unused containers, images, volumes
docker system prune -a --volumes

# Keep only what's needed
docker volume prune
docker image prune -a
```

**b) Check disk usage:**
```bash
df -h
du -sh /var/lib/docker
```

**c) Clean Airflow logs:**
```bash
# Remove old logs
rm -rf logs/*

# Or set retention in airflow.cfg
```

---

## Getting Help

### 20. Where to Find More Help

**Check Logs First:**
```bash
# Airflow webserver
docker-compose logs airflow-webserver

# Airflow scheduler
docker-compose logs airflow-scheduler

# PostgreSQL
docker-compose logs postgres

# All services
docker-compose logs
```

**Enable Debug Mode:**
```bash
# In .env:
AIRFLOW__LOGGING__LOGGING_LEVEL=DEBUG
```

**Official Resources:**
- Airflow Docs: https://airflow.apache.org/docs/
- Airflow GitHub Issues: https://github.com/apache/airflow/issues
- Stack Overflow: Tag `apache-airflow`
- Airflow Slack: https://apache-airflow.slack.com/

**Project-Specific:**
- Review README.md for setup steps
- Check LEARNING_GUIDE.md for concepts
- Test connections: `make test-connections`

---

## Quick Diagnostic Commands

```bash
# System check
docker --version
docker-compose --version
python --version

# Service status
docker-compose ps

# Resource usage
docker stats --no-stream

# Logs (last 50 lines)
docker-compose logs --tail=50

# Restart everything
docker-compose restart

# Full reset (WARNING: Deletes data)
docker-compose down -v
docker-compose up -d

# Test connections
make test-connections

# View database
docker-compose exec postgres psql -U airflow -d airflow -c "SELECT * FROM weather_data LIMIT 5;"
```

---

## Prevention Tips

✅ **Always check logs first**  
✅ **Restart containers after .env changes**  
✅ **Wait 30-60 seconds after starting services**  
✅ **Test API key separately before using in pipeline**  
✅ **Monitor resource usage regularly**  
✅ **Keep Docker and Docker Compose updated**  
✅ **Regular backups of database**  
✅ **Document any custom changes**  

---

**Still stuck? Create an issue with:**
1. Error message (full text)
2. Relevant logs
3. System info (OS, Docker version)
4. Steps to reproduce
