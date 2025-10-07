# Deployment Guide

This guide covers various deployment scenarios for the Agentic OCR system.

## Table of Contents

- [Local Deployment](#local-deployment)
- [Docker Deployment](#docker-deployment)
- [GitHub Codespaces](#github-codespaces)
- [Cloud Deployment](#cloud-deployment)
- [Production Considerations](#production-considerations)

## Local Deployment

### System Requirements

**Minimum**:

- CPU: 4 cores
- RAM: 8GB
- Storage: 5GB
- OS: Windows 10+, Ubuntu 20.04+, macOS 12+

**Recommended**:

- CPU: 8+ cores
- RAM: 16GB
- Storage: 20GB SSD
- OS: Ubuntu 22.04 LTS

### Installation

#### Option 1: Using Setup Scripts (Recommended)

**Linux/Mac**:

```bash
chmod +x setup.sh
./setup.sh
```

**Windows**:

```powershell
.\setup.ps1
```

#### Option 2: Manual Installation

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Setup environment
uv venv .venv
source .venv/bin/activate

# Install dependencies
uv pip install -e .

# Create directories
mkdir -p data/{input,output,temp} models logs

# Download models
uv run python -m src.cli setup
```

### Running

```bash
# Activate environment
source .venv/bin/activate

# Process PDFs
uv run python -m src.cli batch data/input
```

## Docker Deployment

### Build Image

```bash
docker build -t agentic-ocr:latest .
```

### Run Container

#### Single Command

```bash
docker run --rm \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  -e MAX_WORKERS=8 \
  agentic-ocr:latest \
  python -m src.cli batch /app/data/input
```

#### Docker Compose

```bash
# Start services
docker-compose up -d

# Process files
docker-compose exec agentic-ocr \
  python -m src.cli batch /app/data/input

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Docker Configuration

#### Resource Limits

Edit `docker-compose.yml`:

```yaml
deploy:
  resources:
    limits:
      cpus: '16'
      memory: 60G
    reservations:
      cpus: '8'
      memory: 32G
```

#### Environment Variables

Create `.env` file:

```bash
MAX_WORKERS=8
BATCH_SIZE=4
DPI=300
```

## GitHub Codespaces

### Setup

1. **Create Codespace**:
   - Click "Code" → "Codespaces" → "New codespace"
   - Select: **16-core, 64GB RAM**

2. **Wait for Setup**:
   - Automatic via `.devcontainer/devcontainer.json`
   - Takes ~5 minutes

3. **Download Models**:

   ```bash
   uv run python -m src.cli setup
   ```

### Usage in Codespaces

```bash
# Process PDFs
uv run python -m src.cli batch data/input

# With high performance settings
MAX_WORKERS=14 BATCH_SIZE=6 \
  uv run python -m src.cli batch data/input
```

### Port Forwarding

Llamafile server (port 8080) is automatically forwarded.

### Resource Optimization

Codespaces-specific settings in `.devcontainer/devcontainer.json`:

```json
{
  "hostRequirements": {
    "cpus": 16,
    "memory": "64gb",
    "storage": "64gb"
  }
}
```

## Cloud Deployment

### AWS EC2

#### Instance Recommendation

- Type: **c6i.4xlarge** (16 vCPU, 32GB RAM)
- AMI: Ubuntu 22.04 LTS
- Storage: 50GB gp3 SSD

#### Setup

```bash
# SSH into instance
ssh -i key.pem ubuntu@ec2-instance

# Install dependencies
sudo apt-get update
sudo apt-get install -y git python3.11 python3.11-venv

# Clone repository
git clone <repo-url>
cd agentic-ocr-3

# Run setup
./setup.sh

# Process files
uv run python -m src.cli batch data/input
```

#### Using Docker

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Build and run
docker-compose up -d
```

### Google Cloud Platform

#### Compute Engine

- Machine type: **n2-standard-16** (16 vCPU, 64GB RAM)
- Boot disk: Ubuntu 22.04 LTS, 50GB SSD

#### Setup

Same as AWS EC2 above.

### Azure Virtual Machines

#### VM Recommendation

- Size: **Standard_D16s_v5** (16 vCPU, 64GB RAM)
- Image: Ubuntu 22.04 LTS
- Disk: 50GB Premium SSD

#### Setup

Same as AWS EC2 above.

### Container Orchestration

#### Kubernetes

Create deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agentic-ocr
spec:
  replicas: 3
  selector:
    matchLabels:
      app: agentic-ocr
  template:
    metadata:
      labels:
        app: agentic-ocr
    spec:
      containers:
      - name: agentic-ocr
        image: agentic-ocr:latest
        resources:
          limits:
            cpu: "8"
            memory: "32Gi"
          requests:
            cpu: "4"
            memory: "16Gi"
        volumeMounts:
        - name: data
          mountPath: /app/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: agentic-ocr-data
```

## Production Considerations

### Security

1. **Input Validation**:
   - Verify PDF file integrity
   - Limit file sizes
   - Sanitize file names

2. **Network Security**:
   - Use private networks for model server
   - Implement API authentication
   - Enable HTTPS for external access

3. **Container Security**:
   - Use non-root user in containers
   - Scan images for vulnerabilities
   - Keep dependencies updated

### Performance Optimization

#### CPU-Bound Workloads

```bash
# Maximize CPU utilization
MAX_WORKERS=$(nproc)
BATCH_SIZE=4
```

#### Memory-Constrained

```bash
# Reduce memory usage
MAX_WORKERS=4
BATCH_SIZE=2
```

#### I/O Optimization

- Use SSD storage
- Mount `/app/data/temp` on fast storage
- Consider RAM disk for temporary files:

```bash
# Create RAM disk (Linux)
sudo mount -t tmpfs -o size=8G tmpfs /app/data/temp
```

### Monitoring

#### Basic Monitoring

```bash
# System resources
htop

# Docker stats
docker stats

# Disk usage
du -sh data/*
```

#### Advanced Monitoring

**Prometheus + Grafana**:

1. Add metrics endpoint to application
2. Configure Prometheus scraping
3. Create Grafana dashboards

**CloudWatch (AWS)**:

```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/...
sudo dpkg -i amazon-cloudwatch-agent.deb

# Configure metrics collection
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl ...
```

### Logging

#### Application Logs

```bash
# View logs
tail -f logs/app.log

# Rotate logs
logrotate /etc/logrotate.d/agentic-ocr
```

#### Docker Logs

```bash
# View container logs
docker logs agentic-ocr -f --tail 100

# Configure log driver
docker run --log-driver=json-file \
  --log-opt max-size=10m \
  --log-opt max-file=3 \
  agentic-ocr
```

### Backup and Recovery

#### Data Backup

```bash
# Backup models
tar -czf models-backup.tar.gz models/

# Backup configuration
tar -czf config-backup.tar.gz .env pyproject.toml

# Backup to S3 (AWS)
aws s3 sync data/output/ s3://bucket/backups/
```

#### Disaster Recovery

1. **Document configuration**
2. **Automate backups**
3. **Test recovery procedures**
4. **Keep models accessible**

### Scaling

#### Vertical Scaling

Increase resources on single machine:

- More CPU cores → More workers
- More RAM → Larger batch sizes
- Faster storage → Better I/O

#### Horizontal Scaling

Distribute across multiple machines:

1. **Shared Storage**: NFS, S3, GCS
2. **Task Queue**: Celery, RQ, BullMQ
3. **Load Balancer**: Nginx, HAProxy
4. **Coordination**: Redis, RabbitMQ

Example architecture:

```plaintext
                    ┌─────────────┐
                    │Load Balancer│
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
     ┌────▼────┐      ┌────▼────┐     ┌────▼────┐
     │Worker 1 │      │Worker 2 │     │Worker N │
     └────┬────┘      └────┬────┘     └────┬────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
                    ┌──────▼──────┐
                    │Task Queue   │
                    │(Redis/RMQ)  │
                    └─────────────┘
```

### Cost Optimization

#### Cloud Costs

1. **Use Spot/Preemptible Instances**: 60-90% savings
2. **Autoscaling**: Scale down during low usage
3. **Reserved Instances**: Long-term commitments
4. **Storage Tiers**: Move old outputs to cheaper storage

#### Example: AWS Spot Instances

```bash
# Launch spot instance
aws ec2 run-instances \
  --instance-type c6i.4xlarge \
  --instance-market-options \
    '{"MarketType":"spot","SpotOptions":{"MaxPrice":"0.20"}}' \
  ...
```

### Health Checks

#### Application Health

```bash
# Simple health check
curl http://localhost:8080/health

# Docker health check (in Dockerfile)
HEALTHCHECK --interval=30s --timeout=10s \
  CMD python -c "import sys; sys.exit(0)"
```

#### Kubernetes Liveness Probe

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 10
```

### Troubleshooting

#### Common Issues

**Out of Memory**:

```bash
# Check memory usage
free -h

# Reduce workers
MAX_WORKERS=2 BATCH_SIZE=1
```

**Slow Processing**:

```bash
# Check CPU usage
top

# Check I/O wait
iostat -x 1

# Profile application
python -m cProfile -o profile.stats -m src.cli batch data/input
```

**Model Errors**:

```bash
# Re-download models
uv run python -m src.cli setup --force

# Check model file
ls -lh models/
md5sum models/ibm-granite-docling-258M-f16.gguf
```

## Maintenance

### Updates

```bash
# Update dependencies
uv pip install --upgrade -e .

# Update models (if new version available)
uv run python -m src.cli setup --force

# Rebuild Docker image
docker-compose build --no-cache
```

### Cleanup

```bash
# Clean temporary files
rm -rf data/temp/*

# Clean old outputs (keep last 30 days)
find data/output -mtime +30 -delete

# Clean Docker
docker system prune -af
```

## Support

For deployment issues:

- Check logs first
- Review [README.md](README.md)
- Create GitHub issue with deployment details

## Next Steps

After deployment:

1. Test with sample PDFs
2. Configure monitoring
3. Set up backups
4. Document your configuration
5. Train team on usage
