# Learning Guide: Understanding Apache Airflow

This guide explains the key concepts demonstrated in this project.

---

## Table of Contents
1. [What is Apache Airflow?](#what-is-apache-airflow)
2. [Core Concepts](#core-concepts)
3. [Project Architecture](#project-architecture)
4. [Understanding the DAG](#understanding-the-dag)
5. [Operators Explained](#operators-explained)
6. [Task Dependencies](#task-dependencies)
7. [XCom (Cross Communication)](#xcom-cross-communication)
8. [Error Handling & Retries](#error-handling--retries)
9. [Scheduling](#scheduling)
10. [Best Practices](#best-practices)

---

## What is Apache Airflow?

Apache Airflow is a platform to programmatically author, schedule, and monitor workflows.

**Key Benefits:**
- **Dynamic**: Pipelines are defined in Python, allowing for dynamic pipeline generation
- **Extensible**: Easy to define custom operators and extend functionality
- **Scalable**: Can execute tasks in parallel across multiple workers
- **Monitored**: Rich UI for monitoring, debugging, and managing workflows

**Use Cases:**
- ETL (Extract, Transform, Load) pipelines
- Data warehouse maintenance
- Machine learning pipelines
- Business process automation
- Report generation

---

## Core Concepts

### 1. DAG (Directed Acyclic Graph)
A DAG is a collection of tasks with dependencies between them.

```python
with DAG(
    dag_id='my_pipeline',           # Unique identifier
    schedule_interval='@daily',     # How often to run
    start_date=days_ago(1),        # When to start
    catchup=False,                 # Don't backfill
) as dag:
    # Tasks go here
```

**Key Properties:**
- **Directed**: Tasks flow in one direction
- **Acyclic**: No circular dependencies
- **Graph**: Visual representation of workflow

### 2. Operators
Operators define what actually gets done in each task.

**Common Operator Types:**
- `PythonOperator`: Execute Python functions
- `BashOperator`: Execute bash commands
- `PostgresOperator`: Execute SQL queries
- `EmailOperator`: Send emails
- `HTTPOperator`: Make HTTP requests

### 3. Tasks
A task is an instantiated operator - a node in the DAG.

```python
task1 = PythonOperator(
    task_id='my_task',
    python_callable=my_function,
)
```

### 4. Task Instances
When a DAG runs, each task becomes a task instance with:
- Execution date
- State (running, success, failed, etc.)
- Logs
- Duration

---

## Project Architecture

```
Weather Pipeline Architecture
├─────────────────────────────────────────────────┐
│                                                  │
│  ┌──────────────────────────────────────────┐  │
│  │         Airflow Webserver                │  │
│  │         (UI on port 8080)                │  │
│  └──────────────────────────────────────────┘  │
│                     │                           │
│  ┌──────────────────▼──────────────────────┐  │
│  │         Airflow Scheduler                │  │
│  │    (Triggers DAGs on schedule)           │  │
│  └──────────────────┬──────────────────────┘  │
│                     │                           │
│  ┌──────────────────▼──────────────────────┐  │
│  │           DAG Executor                   │  │
│  │      (Runs tasks in sequence)            │  │
│  └─┬────────────────────────────────────┬──┘  │
│    │                                     │     │
│    ▼                                     ▼     │
│  ┌────────────────┐              ┌────────┐   │
│  │ OpenWeatherMap │              │ Postgres│   │
│  │      API       │              │   DB    │   │
│  └────────────────┘              └────────┘   │
│                                                 │
└─────────────────────────────────────────────────┘
```

**Components:**
1. **Webserver**: Provides UI for monitoring
2. **Scheduler**: Triggers DAG runs based on schedule
3. **Executor**: Runs the actual tasks
4. **Database**: Stores metadata (task states, logs, etc.)

---

## Understanding the DAG

### Our Weather Pipeline DAG

```python
weather_data_pipeline
├── create_table              # Initialize database schema
├── fetch_weather_data        # Call API to get data
├── validate_weather_data     # Check data quality
├── transform_weather_data    # Add computed fields
├── load_to_database          # Save to PostgreSQL
├── generate_report           # Create summary
├── cleanup_old_data          # Remove old records
└── success_notification      # Log success
```

### Task Flow Explained

**1. Create Table**
```python
create_table = PostgresOperator(
    task_id='create_table',
    postgres_conn_id='postgres_default',
    sql="CREATE TABLE IF NOT EXISTS weather_data (...)"
)
```
- Ensures database schema exists
- Idempotent (can run multiple times safely)
- Creates indexes for performance

**2. Fetch Weather Data**
```python
fetch_data = PythonOperator(
    task_id='fetch_weather_data',
    python_callable=fetch_weather_data,
)
```
- Calls OpenWeatherMap API
- Fetches data for multiple cities
- Pushes data to XCom for next tasks

**3. Validate Data**
```python
validate_data = PythonOperator(
    task_id='validate_weather_data',
    python_callable=validate_weather_data,
)
```
- Checks for required fields
- Validates data ranges (temp, humidity)
- Raises error if validation fails

**4. Transform Data**
```python
transform_data = PythonOperator(
    task_id='transform_weather_data',
    python_callable=transform_weather_data,
)
```
- Adds temperature categories
- Calculates comfort index
- Enriches data with computed fields

**5. Load to Database**
```python
load_data = PythonOperator(
    task_id='load_to_database',
    python_callable=load_to_database,
)
```
- Inserts transformed data into PostgreSQL
- Uses parameterized queries (SQL injection safe)
- Handles errors gracefully

**6. Generate Report & Cleanup**
- Creates daily summary
- Removes old data (data retention)
- Parallel execution for efficiency

---

## Operators Explained

### PythonOperator
Executes a Python function.

```python
def my_function(**context):
    # Access execution context
    execution_date = context['execution_date']
    
    # Push data to XCom
    context['task_instance'].xcom_push(key='my_key', value=data)
    
    return result

task = PythonOperator(
    task_id='my_task',
    python_callable=my_function,
    provide_context=True,  # Pass context to function
)
```

### PostgresOperator
Executes SQL queries.

```python
task = PostgresOperator(
    task_id='run_query',
    postgres_conn_id='postgres_default',
    sql="SELECT * FROM table WHERE date = '{{ ds }}'",  # Template
)
```

### BashOperator
Executes bash commands.

```python
task = BashOperator(
    task_id='print_date',
    bash_command='date',
)
```

---

## Task Dependencies

### Linear Dependencies
```python
task1 >> task2 >> task3  # task1, then task2, then task3
```

### Fan-out (Parallel)
```python
task1 >> [task2, task3, task4]  # task2-4 run in parallel
```

### Fan-in (Join)
```python
[task1, task2, task3] >> task4  # Wait for all before task4
```

### Complex Dependencies
```python
task1 >> task2 >> [task3, task4]
[task3, task4] >> task5
```

### Visual Representation
```
task1 ──→ task2 ──┬──→ task3 ──┬──→ task5
                  └──→ task4 ──┘
```

---

## XCom (Cross Communication)

XCom allows tasks to exchange small amounts of data.

### Pushing Data
```python
def producer(**context):
    data = {'key': 'value'}
    context['task_instance'].xcom_push(key='my_data', value=data)
    return data  # Also pushed automatically
```

### Pulling Data
```python
def consumer(**context):
    data = context['task_instance'].xcom_pull(
        task_ids='producer_task',
        key='my_data'
    )
    print(data)
```

**Important Notes:**
- XCom is stored in Airflow's metadata database
- Keep XCom data small (< 1 MB)
- For large data, use external storage (S3, database)

---

## Error Handling & Retries

### Automatic Retries
```python
default_args = {
    'retries': 3,                              # Retry 3 times
    'retry_delay': timedelta(minutes=5),       # Wait 5 min
    'retry_exponential_backoff': True,         # Increase delay
    'max_retry_delay': timedelta(minutes=30),  # Max wait
}
```

**Retry Behavior:**
- Attempt 1: Immediate
- Attempt 2: After 5 minutes
- Attempt 3: After 10 minutes (exponential)
- Attempt 4: After 20 minutes
- Max: 30 minutes

### Error Handling in Functions
```python
def my_task(**context):
    try:
        # Your logic
        result = api_call()
        
    except requests.exceptions.Timeout:
        # Log and re-raise to trigger retry
        logger.error("API timeout")
        raise
        
    except ValueError as e:
        # Log and fail task
        logger.error(f"Validation error: {e}")
        raise
    
    return result
```

### Task-level Retries
```python
task = PythonOperator(
    task_id='my_task',
    python_callable=my_function,
    retries=5,  # Override default
)
```

---

## Scheduling

### Cron Expressions
```python
schedule_interval='0 */6 * * *'  # Every 6 hours
```

**Common Schedules:**
```python
'@hourly'        # Every hour
'@daily'         # Midnight daily
'@weekly'        # Sunday midnight
'@monthly'       # 1st of month midnight
'0 */6 * * *'   # Every 6 hours
'*/15 * * * *'  # Every 15 minutes
'0 9 * * 1-5'   # 9 AM weekdays
```

### Execution Date vs Run Date
- **Execution Date**: Logical date (start of period)
- **Run Date**: When task actually runs

Example: Daily DAG for Jan 28
- Execution date: Jan 28 00:00
- Run date: Jan 29 00:00

### Catchup
```python
catchup=False  # Don't backfill historical runs
```

---

## Best Practices

### 1. Idempotency
Tasks should produce same result when run multiple times.

```python
# Good: Idempotent
INSERT INTO table ... ON CONFLICT DO UPDATE

# Bad: Not idempotent
INSERT INTO table ...  # Duplicates on retry
```

### 2. Small XCom
```python
# Good: Small data
xcom_push(key='count', value=100)

# Bad: Large data
xcom_push(key='dataframe', value=huge_df)  # Use database instead
```

### 3. Task Atomicity
Each task should do one thing.

```python
# Good: Separate concerns
fetch_data >> validate_data >> transform_data

# Bad: Everything in one task
fetch_validate_transform_data  # Hard to debug
```

### 4. Error Handling
```python
# Good: Specific exceptions
try:
    result = api_call()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 429:
        raise AirflowTaskTimeout("Rate limited")
    raise

# Bad: Generic catch-all
try:
    result = api_call()
except:
    pass  # Silently fails
```

### 5. Logging
```python
import logging
logger = logging.getLogger(__name__)

def my_task(**context):
    logger.info("Starting task")
    logger.debug(f"Processing {len(data)} records")
    logger.warning("API rate limit approaching")
    logger.error("Failed to connect")
```

### 6. Documentation
```python
"""
Task: fetch_weather_data

Fetches weather data from OpenWeatherMap API.

Returns:
    List[Dict]: Weather data for each city

Raises:
    ValueError: If API key not configured
    requests.HTTPError: If API call fails
"""
```

---

## Next Steps

1. **Modify the Pipeline**
   - Add more cities
   - Change transformation logic
   - Add new data sources

2. **Explore Airflow UI**
   - Graph view: See task dependencies
   - Tree view: See historical runs
   - Gantt chart: See task durations

3. **Advanced Features**
   - Sensors (wait for conditions)
   - Branch operators (conditional logic)
   - SubDAGs (modular workflows)
   - Dynamic DAG generation

4. **Production Deployment**
   - Set up monitoring
   - Configure alerts
   - Implement CI/CD
   - Use Kubernetes for scaling

---

## Glossary

- **DAG**: Directed Acyclic Graph - your workflow
- **Operator**: Template for a task
- **Task**: Instance of an operator
- **Task Instance**: Specific run of a task
- **XCom**: Cross-communication between tasks
- **Hook**: Interface to external systems
- **Connection**: Credentials for external systems
- **Executor**: How tasks are executed (Local, Celery, Kubernetes)
- **Scheduler**: Triggers DAGs based on schedule
- **Webserver**: Provides UI

---

## Additional Resources

- Official Docs: https://airflow.apache.org/docs/
- Best Practices: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
- API Reference: https://airflow.apache.org/docs/apache-airflow/stable/_api/index.html
- Community: https://airflow.apache.org/community/

---

**Happy Learning! 🚀**
