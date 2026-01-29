# Production Deployment Guide

This guide covers deploying the Weather Pipeline to production environments.

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [AWS EC2 Deployment](#aws-ec2-deployment)
3. [Google Cloud Platform (GCP)](#google-cloud-platform)
4. [Azure Deployment](#azure-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [Security Best Practices](#security-best-practices)
7. [Monitoring & Alerts](#monitoring--alerts)
8. [Backup & Recovery](#backup--recovery)

---

## Prerequisites

- [ ] Cloud account (AWS/GCP/Azure)
- [ ] Domain name (optional, for SSL)
- [ ] Production API keys
- [ ] Monitoring tools configured
- [ ] Backup strategy defined

---

## AWS EC2 Deployment

### Step 1: Launch EC2 Instance

```bash
# Recommended instance: t3.medium or larger
# OS: Ubuntu 22.04 LTS
# Storage: 30GB+ SSD

# Connect to instance
ssh -i your-key.pem ubuntu@your-ec2-ip
```

### Step 2: Install Dependencies

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu
newgrp docker

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.23.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install Git
sudo apt-get install -y git
```

### Step 3: Deploy Application

```bash
# Clone repository
git clone your-repo-url
cd airflow-weather-pipeline

# Create production .env
nano .env
# Add production credentials

# Start services
docker-compose up -d

# Verify
docker-compose ps
```

### Step 4: Configure Security Groups

**Inbound Rules:**
```
Port 22   (SSH)       - Your IP only
Port 8080 (Airflow)   - Your IP or load balancer
Port 5432 (PostgreSQL) - Internal only
```

### Step 5: Set Up Nginx Reverse Proxy

```bash
# Install Nginx
sudo apt-get install -y nginx

# Configure Nginx
sudo nano /etc/nginx/sites-available/airflow
```

**Nginx Configuration:**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/airflow /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 6: SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal (already configured by certbot)
sudo certbot renew --dry-run
```

---

## Google Cloud Platform (GCP)

### Step 1: Create VM Instance

```bash
# Using gcloud CLI
gcloud compute instances create airflow-instance \
    --machine-type=n1-standard-2 \
    --zone=us-central1-a \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=30GB \
    --tags=airflow-server

# SSH into instance
gcloud compute ssh airflow-instance --zone=us-central1-a
```

### Step 2: Configure Firewall

```bash
# Allow Airflow port
gcloud compute firewall-rules create allow-airflow \
    --allow=tcp:8080 \
    --source-ranges=0.0.0.0/0 \
    --target-tags=airflow-server
```

### Step 3: Deploy Application

Follow the same steps as AWS EC2 deployment (Steps 2-6).

### Step 4: Set Up Cloud SQL (Optional)

```bash
# Create PostgreSQL instance
gcloud sql instances create airflow-db \
    --database-version=POSTGRES_14 \
    --tier=db-f1-micro \
    --region=us-central1

# Update .env with Cloud SQL connection
```

---

## Azure Deployment

### Step 1: Create Virtual Machine

```bash
# Using Azure CLI
az vm create \
    --resource-group airflow-rg \
    --name airflow-vm \
    --image Ubuntu2204 \
    --size Standard_B2s \
    --admin-username azureuser \
    --generate-ssh-keys

# Get public IP
az vm show -d -g airflow-rg -n airflow-vm --query publicIps -o tsv
```

### Step 2: Configure Network Security Group

```bash
# Allow Airflow port
az vm open-port \
    --resource-group airflow-rg \
    --name airflow-vm \
    --port 8080
```

### Step 3: Deploy Application

Follow the same steps as AWS EC2 deployment.

---

## Kubernetes Deployment

### Using Helm Chart

```bash
# Add Airflow Helm repo
helm repo add apache-airflow https://airflow.apache.org
helm repo update

# Create values.yaml
cat > values.yaml <<EOF
executor: KubernetesExecutor

postgresql:
  enabled: true
  postgresqlPassword: changeme

env:
  - name: OPENWEATHER_API_KEY
    value: "your-api-key"

dags:
  gitSync:
    enabled: true
    repo: https://github.com/your-repo
    branch: main
    subPath: dags
EOF

# Install Airflow
helm install airflow apache-airflow/airflow -f values.yaml

# Forward port to access UI
kubectl port-forward svc/airflow-webserver 8080:8080
```

### Custom Kubernetes Manifests

See `k8s/` directory for custom Kubernetes manifests:
- `deployment.yaml` - Airflow deployment
- `service.yaml` - Kubernetes service
- `configmap.yaml` - Configuration
- `secrets.yaml` - Sensitive data

---

## Security Best Practices

### 1. Environment Variables

```bash
# Never commit .env to version control
# Use secrets management
```

**AWS Secrets Manager:**
```bash
aws secretsmanager create-secret \
    --name airflow/api-key \
    --secret-string "your-api-key"
```

**GCP Secret Manager:**
```bash
echo -n "your-api-key" | gcloud secrets create api-key --data-file=-
```

### 2. Airflow Security

**Update `airflow.cfg`:**
```ini
[webserver]
expose_config = False
web_server_ssl_cert = /path/to/cert.pem
web_server_ssl_key = /path/to/key.pem

[core]
fernet_key = your-generated-fernet-key
```

**Generate Fernet Key:**
```python
from cryptography.fernet import Fernet
fernet_key = Fernet.generate_key()
print(fernet_key.decode())
```

### 3. Database Security

```bash
# Use strong passwords
# Enable SSL connections
# Restrict network access
# Regular backups
```

### 4. API Keys

```bash
# Rotate keys regularly
# Use separate keys for dev/prod
# Store in secrets manager
# Monitor usage
```

### 5. Authentication

**Enable RBAC:**
```python
# airflow.cfg
[webserver]
rbac = True
```

**Create Users:**
```bash
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password secure_password
```

---

## Monitoring & Alerts

### 1. Airflow Metrics

**Enable StatsD:**
```ini
[metrics]
statsd_on = True
statsd_host = localhost
statsd_port = 8125
```

### 2. Application Monitoring

**Prometheus + Grafana:**
```bash
# Install Prometheus
docker run -d -p 9090:9090 prom/prometheus

# Install Grafana
docker run -d -p 3000:3000 grafana/grafana
```

### 3. Log Aggregation

**ELK Stack (Elasticsearch, Logstash, Kibana):**
```bash
# Configure log shipping
# Centralize logs from all services
# Set up dashboards
```

### 4. Alerts

**Email Alerts:**
```python
default_args = {
    'email': ['alerts@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
}
```

**Slack Alerts:**
```python
from airflow.providers.slack.operators.slack_webhook import SlackWebhookOperator

alert = SlackWebhookOperator(
    task_id='slack_alert',
    http_conn_id='slack_webhook',
    message='Pipeline failed!',
)
```

**PagerDuty Integration:**
```python
from airflow.providers.pagerduty.operators.pagerduty import PagerdutyOperator
```

---

## Backup & Recovery

### 1. Database Backup

**Automated PostgreSQL Backup:**
```bash
# Create backup script
cat > /usr/local/bin/backup-postgres.sh <<EOF
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T postgres pg_dump -U airflow airflow > /backups/airflow_$DATE.sql
# Upload to S3
aws s3 cp /backups/airflow_$DATE.sql s3://your-bucket/backups/
# Keep only last 7 days locally
find /backups -type f -mtime +7 -delete
EOF

chmod +x /usr/local/bin/backup-postgres.sh

# Add to crontab
crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-postgres.sh
```

### 2. DAG Version Control

```bash
# Keep DAGs in Git
git add dags/
git commit -m "Update pipeline"
git push origin main
```

### 3. Disaster Recovery Plan

1. **RTO (Recovery Time Objective)**: 1 hour
2. **RPO (Recovery Point Objective)**: 24 hours

**Recovery Steps:**
```bash
# 1. Launch new instance
# 2. Install Docker/Docker Compose
# 3. Clone repository
# 4. Restore database from backup
# 5. Update DNS
# 6. Verify functionality
```

---

## High Availability Setup

### Load Balancer Configuration

**AWS Application Load Balancer:**
```bash
# Create target group
# Add EC2 instances
# Configure health checks
# Set up auto-scaling
```

### Database Replication

**PostgreSQL Streaming Replication:**
```bash
# Primary database configuration
# Standby database setup
# Automatic failover with Patroni
```

---

## Cost Optimization

### 1. Right-sizing

```bash
# Monitor resource usage
# Start with smaller instances
# Scale up as needed
```

### 2. Reserved Instances

```bash
# Use reserved instances for production
# Spot instances for development
```

### 3. Auto-scaling

```bash
# Scale workers based on queue length
# Scale down during off-hours
```

---

## Maintenance

### Regular Tasks

**Daily:**
- Monitor DAG runs
- Check error logs
- Verify data quality

**Weekly:**
- Review resource usage
- Update dependencies
- Test backups

**Monthly:**
- Security updates
- Performance tuning
- Capacity planning

**Quarterly:**
- API key rotation
- Security audit
- Disaster recovery test

---

## Rollback Procedure

```bash
# 1. Stop services
docker-compose down

# 2. Checkout previous version
git checkout previous-tag

# 3. Restore database if needed
docker-compose exec postgres psql -U airflow -d airflow < backup.sql

# 4. Start services
docker-compose up -d

# 5. Verify functionality
make test-connections
```

---

## Checklist: Production Ready

- [ ] SSL/TLS enabled
- [ ] Firewall configured
- [ ] Secrets in secrets manager
- [ ] Monitoring set up
- [ ] Alerts configured
- [ ] Backups automated
- [ ] Documentation updated
- [ ] Disaster recovery tested
- [ ] Performance tested
- [ ] Security audit completed

---

## Support & Troubleshooting

### Common Production Issues

**High CPU Usage:**
- Scale up instance
- Optimize DAG logic
- Reduce parallelism

**Database Connection Issues:**
- Check connection pool settings
- Verify network connectivity
- Review firewall rules

**DAG Import Errors:**
- Check DAG syntax
- Verify dependencies installed
- Review logs in Airflow UI

---

**Production deployment completed! 🚀**
