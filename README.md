# Claude Code Telemetry Monitoring Stack

A complete observability stack for monitoring Claude Code telemetry data using OpenTelemetry, Prometheus, Loki, Tempo, and Grafana.

## Architecture Overview

```
┌─────────────────┐
│   Claude Code   │
│  (OTLP Client)  │
└────────┬────────┘
         │ OTLP (gRPC/HTTP)
         │ Port 4317/4318
         ▼
┌──────────────────────────┐
│  OpenTelemetry Collector │
│    - OTLP Receiver       │
│    - Batch Processor     │
│    - Multiple Exporters  │
└──────┬──────┬────────┬───┘
       │      │        │
       │      │        └──────────┐
       │      │                   │
       │      ▼                   ▼
       │  ┌────────┐         ┌────────┐
       │  │  Loki  │         │ Tempo  │
       │  │ (Logs) │         │(Traces)│
       │  └────────┘         └────────┘
       │
       ▼
  ┌────────────┐
  │ Prometheus │
  │ (Metrics)  │
  └─────┬──────┘
        │
        │  All data sources
        │  queried by ▼
     ┌──────────────┐
     │   Grafana    │
     │ Dashboards & │
     │ Visualization│
     └──────────────┘
```

## Features

- **Metrics Collection**: Request rates, latency percentiles, error rates, token usage
- **Log Aggregation**: Centralized log storage and searching with Loki
- **Distributed Tracing**: End-to-end request tracing with Tempo
- **Pre-built Dashboards**:
  - Telemetry Overview - High-level metrics and health
  - Performance Analysis - Token usage, response times, model performance
  - Error Tracking - Error rates, status codes, failure patterns
  - Resource Usage - Rate limits, concurrent requests, resource consumption
- **Data Retention**:
  - Metrics: 15 days (Prometheus)
  - Logs: 31 days (Loki)
  - Traces: 30 days (Tempo)

## Prerequisites

- Docker and Docker Compose installed
- Claude Code configured with OTLP telemetry enabled
- Minimum 4GB RAM available for Docker
- Ports available: 3001, 3100, 3200, 4317, 4318, 9090, 9096, 9464

## Environment Configuration

Before starting the stack, configure your environment variables:

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your preferred settings
nano .env  # or use your preferred editor
```

**Key Configuration Options**:

- **GRAFANA_ADMIN_USER** / **GRAFANA_ADMIN_PASSWORD**: Grafana login credentials (change from defaults!)
- **ENVIRONMENT**: Environment label (`development`, `staging`, `production`)
- **PROMETHEUS_RETENTION**: Metrics retention period (default: `15d`)
- **LOKI_RETENTION_HOURS**: Log retention in hours (default: `744` = 31 days)
- **TEMPO_RETENTION_HOURS**: Trace retention in hours (default: `720` = 30 days)

> **🔒 SECURITY NOTE**
> Always change the default Grafana credentials (`admin/admin`) in your `.env` file before deploying to production or any shared environment.

For complete configuration options, see `.env.example`.

## Quick Start

### 1. Start the Monitoring Stack

```bash
# Clone or navigate to this directory
cd ClaudeCodeMonitoringStack

# Start all services
docker-compose up -d

# Verify all services are running
docker-compose ps
```

Expected output: All 5 services (otel-collector, prometheus, loki, tempo, grafana) should be "Up".

### 2. Configure Claude Code

Configure Claude Code to send telemetry to the OpenTelemetry Collector:

**Option A: Environment Variable**
```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
```

**Option B: Claude Code Settings**

Add to your Claude Code settings file (location varies by OS):

```json
{
  "telemetry": {
    "enabled": true,
    "endpoint": "http://localhost:4317",
    "protocol": "grpc"
  }
}
```

**Option C: Command Line Flag**
```bash
claude --telemetry-endpoint=http://localhost:4317
```

### 3. Access Grafana

1. Open your browser to http://localhost:3001
2. Login with the credentials you configured in your `.env` file:
   - **Username**: Value of `GRAFANA_ADMIN_USER` (default: `admin`)
   - **Password**: Value of `GRAFANA_ADMIN_PASSWORD` (default: `admin`)

   > **⚠️ SECURITY WARNING**
   > If you're using the default credentials (`admin/admin`), **change your password immediately** after first login!
   > Go to: Profile (bottom left) → Change Password
   >
   > Or better yet, update the credentials in your `.env` file before starting the stack.

3. Navigate to **Dashboards** → **Claude Code** folder
4. Open any of the 4 pre-built dashboards

### 4. Verify Data Flow

Test that telemetry is flowing:

```bash
# Send a test request to the OTLP endpoint
curl -v http://localhost:4318/v1/traces

# Check OpenTelemetry Collector logs
docker-compose logs otel-collector | tail -20

# Check that Prometheus is scraping metrics
curl http://localhost:9090/api/v1/targets
```

## Dashboard Descriptions

### 1. Telemetry Overview
**Purpose**: High-level health monitoring and quick status check

**Key Panels**:
- Request Rate: Current requests per second
- Success Rate: Percentage of successful requests (2xx responses)
- Response Time Latency: p50, p95, p99 percentiles
- Active Sessions: Current sessions by service
- Error Count: Real-time error tracking
- Recent Logs: Latest log entries

**Best For**: Daily monitoring, quick health checks, incident detection

### 2. Performance Analysis
**Purpose**: Deep dive into performance metrics and optimization

**Key Panels**:
- Token Usage Over Time: Input/output token consumption
- Response Time by Method: Latency breakdown by HTTP method
- Model Usage Distribution: Which models are being used
- Average Response Time by Model: Performance comparison
- Request Throughput: Success vs total throughput
- Recent Traces: Distributed trace visualization

**Best For**: Performance optimization, capacity planning, cost analysis

### 3. Error Tracking
**Purpose**: Comprehensive error monitoring and debugging

**Key Panels**:
- Error Rate Trend: Error percentage over time
- HTTP Status Code Distribution: 4xx and 5xx breakdown
- Error Rate by Endpoint: Which endpoints are failing
- Top 10 Error Sources: Most problematic endpoints
- Error Logs: Filtered log view showing only errors
- Client Errors (4xx) per Hour: Request-related errors
- Server Errors (5xx) per Hour: System-related errors

**Best For**: Debugging, reliability monitoring, incident response

### 4. Resource Usage
**Purpose**: Monitor rate limits, quotas, and resource consumption

**Key Panels**:
- Rate Limit Headroom: How close to rate limits
- Concurrent Requests: Active request count
- Token Usage per 5 Minutes: Token consumption rate
- Request Queue Depth: Queued vs active requests
- Rate Limit Hits per Hour: When limits are hit
- OpenTelemetry Collector Memory/CPU: Infrastructure health
- Token Usage Summary (24h): Daily token breakdown
- Bandwidth Usage by Method: Network consumption

**Best For**: Capacity planning, rate limit management, cost control

## Service Details

### OpenTelemetry Collector
- **Role**: Receives OTLP telemetry from Claude Code, processes, and exports to backends
- **Endpoint**: `http://localhost:4317` (gRPC), `http://localhost:4318` (HTTP)
- **Config**: `./otel/collector-config.yaml`
- **Metrics**: `http://localhost:8888/metrics`

### Prometheus
- **Role**: Time-series metrics storage and querying
- **UI**: http://localhost:9090
- **Config**: `./prometheus/prometheus.yml`
- **Retention**: 15 days
- **Scrape Interval**: 15 seconds

### Loki
- **Role**: Log aggregation and storage
- **Endpoint**: `http://localhost:3100`
- **Config**: `./loki/local-config.yaml`
- **Retention**: 31 days
- **Storage**: Filesystem (`./data/loki`)

### Tempo
- **Role**: Distributed tracing backend
- **Endpoint**: `http://localhost:3200`
- **Config**: `./tempo/tempo.yaml`
- **Retention**: 30 days
- **Storage**: Filesystem (`./data/tempo`)

### Grafana
- **Role**: Visualization and dashboarding
- **UI**: http://localhost:3001
- **Default Credentials**: admin/admin
- **Dashboards**: Auto-provisioned from `./grafana/dashboards/`
- **Datasources**: Auto-configured (Prometheus, Loki, Tempo)

## Configuration

### Adjusting Retention Periods

**Prometheus** (edit `docker-compose.yml`):
```yaml
command:
  - '--storage.tsdb.retention.time=30d'  # Change from 15d to 30d
```

**Loki** (edit `./loki/local-config.yaml`):
```yaml
limits_config:
  retention_period: 1440h  # Change from 744h (31 days) to 1440h (60 days)
```

**Tempo** (edit `./tempo/tempo.yaml`):
```yaml
compactor:
  compaction:
    block_retention: 1440h  # Change from 720h (30 days) to 1440h (60 days)
```

### Enabling Debug Logging

Edit `./otel/collector-config.yaml`:
```yaml
service:
  telemetry:
    logs:
      level: debug  # Change from 'info' to 'debug'
```

Then restart: `docker-compose restart otel-collector`

### Changing Grafana Admin Password

```bash
# Access Grafana container
docker-compose exec grafana grafana-cli admin reset-admin-password newpassword

# Or set via environment variable in docker-compose.yml
environment:
  - GF_SECURITY_ADMIN_PASSWORD=your-secure-password
```

## Troubleshooting

### No Data in Grafana Dashboards

1. **Check Claude Code is sending telemetry**:
   ```bash
   # Verify OTLP endpoint is configured
   claude --version
   # Should show telemetry configuration
   ```

2. **Verify Collector is receiving data**:
   ```bash
   docker-compose logs otel-collector | grep -i "received"
   ```

3. **Check Prometheus is scraping**:
   - Open http://localhost:9090/targets
   - All targets should show "UP" status

4. **Verify datasource connectivity**:
   - Grafana → Configuration → Data Sources
   - Test each datasource (Prometheus, Loki, Tempo)

### Collector Container Failing

```bash
# Check logs for errors
docker-compose logs otel-collector --tail=50

# Common issues:
# - Port already in use (4317, 4318)
# - Invalid configuration file
# - Insufficient memory

# Validate configuration
docker-compose config

# Restart with verbose logging
docker-compose up otel-collector
```

### High Memory Usage

```bash
# Check container resource usage
docker stats

# Reduce collector memory limit (edit docker-compose.yml):
deploy:
  resources:
    limits:
      memory: 256M  # Reduce from 512M

# Reduce batch size (edit ./otel/collector-config.yaml):
processors:
  batch:
    send_batch_size: 512  # Reduce from 1024
```

### Ports Already in Use

```bash
# Find process using port 4317
lsof -i :4317

# Kill the process or change the port in docker-compose.yml
ports:
  - "14317:4317"  # Map to different host port
```

### Data Not Persisting After Restart

```bash
# Check volume mounts
docker-compose down
docker volume ls

# Named volumes should exist for:
# - prometheus-data
# - loki-data
# - tempo-data
# - grafana-data

# If missing, they're defined in docker-compose.yml under 'volumes:'
```

### Cannot Access Grafana UI

```bash
# Check Grafana logs
docker-compose logs grafana

# Verify port mapping
docker-compose ps grafana
# Should show 0.0.0.0:3001->3000/tcp

# Try accessing via container IP
docker inspect grafana | grep IPAddress
curl http://<container-ip>:3000  # Internal port is still 3000
```

## Maintenance

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f otel-collector

# Last N lines
docker-compose logs --tail=100 prometheus
```

### Restarting Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart grafana

# Restart with rebuild
docker-compose up -d --force-recreate otel-collector
```

### Updating Dashboards

1. Edit JSON files in `./grafana/dashboards/`
2. Dashboards auto-reload within 10 seconds
3. Or force reload: `docker-compose restart grafana`

### Backing Up Data

```bash
# Create backup directory
mkdir -p backups

# Backup all data volumes
docker-compose down
tar czf backups/monitoring-backup-$(date +%Y%m%d).tar.gz data/

# Backup Grafana dashboards (includes modifications)
docker cp $(docker-compose ps -q grafana):/var/lib/grafana ./backups/grafana-backup
```

### Cleanup and Reset

```bash
# Stop and remove containers
docker-compose down

# Remove all data (WARNING: Deletes all metrics, logs, traces)
docker-compose down -v
rm -rf data/

# Start fresh
docker-compose up -d
```

## Performance Tuning

### High Volume Environments

For high-traffic Claude Code deployments:

1. **Increase collector resources** (`docker-compose.yml`):
```yaml
deploy:
  resources:
    limits:
      memory: 2G
      cpus: '2.0'
```

2. **Enable collector scaling**:
```bash
docker-compose up -d --scale otel-collector=3
```

3. **Optimize Prometheus scraping** (`./prometheus/prometheus.yml`):
```yaml
global:
  scrape_interval: 30s  # Increase from 15s for less frequent scraping
```

4. **Use remote storage** for Prometheus (e.g., Thanos, Cortex)

## Security Considerations

- **Change default Grafana password** immediately
- **Enable authentication** on Prometheus and other UIs if exposed
- **Use HTTPS** for production deployments (add reverse proxy)
- **Restrict network access** using Docker networks
- **Sanitize logs** to avoid sensitive data exposure
- **Regularly update** container images for security patches

## Support and Documentation

- **Claude Code Documentation**: https://docs.anthropic.com/claude/docs
- **OpenTelemetry**: https://opentelemetry.io/docs/
- **Prometheus**: https://prometheus.io/docs/
- **Loki**: https://grafana.com/docs/loki/
- **Tempo**: https://grafana.com/docs/tempo/
- **Grafana**: https://grafana.com/docs/grafana/

## License

This monitoring stack configuration is provided as-is for use with Claude Code telemetry.

## Version

- **Stack Version**: 1.0.0
- **Last Updated**: 2025-01-07
- **Compatible with**: Claude Code latest version

---

**Note**: After starting the stack, allow 1-2 minutes for all services to fully initialize before expecting data to appear in Grafana dashboards.
