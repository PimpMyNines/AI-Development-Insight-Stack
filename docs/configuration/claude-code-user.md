# Claude Code User Configuration Guide

Complete guide for individual developers to configure Claude Code telemetry and send data to an OpenTelemetry collector.

## Table of Contents

1. [Overview](#overview)
2. [What is Telemetry?](#what-is-telemetry)
3. [File Locations](#file-locations)
4. [Quick Start](#quick-start)
5. [Complete Configuration Schema](#complete-configuration-schema)
6. [Environment Variable Reference](#environment-variable-reference)
7. [Advanced Configuration](#advanced-configuration)
8. [Remote Collector Setup](#remote-collector-setup)
9. [Verification Steps](#verification-steps)
10. [Troubleshooting](#troubleshooting)

---

## Overview

Claude Code supports OpenTelemetry (OTEL) for sending telemetry data including metrics, logs, and traces to a centralized monitoring system. This guide shows you how to configure Claude Code as an individual developer.

**Key Benefits**:
- Monitor your Claude Code usage patterns
- Track token consumption and costs
- Identify performance bottlenecks
- Debug issues with distributed tracing
- Contribute to team-wide observability

---

## What is Telemetry?

Telemetry is the automatic collection and transmission of data about your Claude Code usage. When enabled, Claude Code sends:

- **Metrics**: Request rates, response times, token usage, error rates
- **Logs**: Structured logs about operations and errors
- **Traces**: End-to-end request tracking across services

**Privacy Note**: User IDs are hashed by the collector for privacy compliance (GDPR). No code content or sensitive data is transmitted.

---

## File Locations

Claude Code configuration is stored in `settings.json`. The location varies by operating system:

### macOS and Linux
```bash
~/.claude/settings.json
```

### Windows
```powershell
%USERPROFILE%\.claude\settings.json
```

### Project-Specific Configuration (Optional)
For project-specific overrides:
```bash
<project-directory>/.claude/settings.local.json
```

**Priority**: Project-specific settings override global settings.

---

## Quick Start

Get telemetry working in under 5 minutes:

### Step 1: Create or Edit settings.json

```bash
# macOS/Linux
mkdir -p ~/.claude
nano ~/.claude/settings.json

# Windows PowerShell
mkdir -Force $env:USERPROFILE\.claude
notepad $env:USERPROFILE\.claude\settings.json
```

### Step 2: Add Minimal Configuration

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "grpc",
    "OTEL_SERVICE_NAME": "claude-code"
  }
}
```

### Step 3: Restart Claude Code

```bash
# Exit any running Claude Code sessions
# Start a new session
claude
```

### Step 4: Verify

```bash
# Check collector logs (if running locally)
docker-compose logs otel-collector | grep -i "received"

# You should see entries like:
# "Traces received: 10"
# "Metrics received: 25"
```

That's it! You're now sending telemetry to the OpenTelemetry collector.

---

## Complete Configuration Schema

Full example with all available OpenTelemetry environment variables:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "grpc",
    "OTEL_SERVICE_NAME": "claude-code",
    "OTEL_RESOURCE_ATTRIBUTES": "deployment.environment=development,user.team=engineering,project.name=my-project",
    "OTEL_EXPORTER_OTLP_HEADERS": "Authorization=Bearer YOUR_TOKEN_HERE",
    "OTEL_EXPORTER_OTLP_TIMEOUT": "10000",
    "OTEL_EXPORTER_OTLP_COMPRESSION": "gzip",
    "OTEL_TRACES_EXPORTER": "otlp",
    "OTEL_METRICS_EXPORTER": "otlp",
    "OTEL_LOGS_EXPORTER": "otlp",
    "OTEL_PROPAGATORS": "tracecontext,baggage",
    "OTEL_LOG_LEVEL": "info"
  }
}
```

**Important**: Replace `YOUR_TOKEN_HERE` with your actual API token if your collector requires authentication.

---

## Environment Variable Reference

Complete reference of all OTEL environment variables supported by Claude Code:

### Core Configuration

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `CLAUDE_CODE_ENABLE_TELEMETRY` | Enable/disable telemetry | `0` (disabled) | `1` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Collector endpoint URL | None | `http://localhost:4317` |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | Protocol to use | `grpc` | `grpc` or `http/protobuf` |
| `OTEL_SERVICE_NAME` | Service name in traces | `claude-code` | `claude-code` |

### Resource Attributes

| Variable | Description | Example |
|----------|-------------|---------|
| `OTEL_RESOURCE_ATTRIBUTES` | Comma-separated key=value pairs | `user.team=engineering,project.name=api` |

**Common Resource Attributes**:
- `deployment.environment`: Environment name (e.g., `development`, `production`)
- `user.team`: Your team or department
- `project.name`: Project you're working on
- `project.repository`: Repository URL
- `user.id`: Your user ID or email (will be hashed)

### Authentication

| Variable | Description | Example |
|----------|-------------|---------|
| `OTEL_EXPORTER_OTLP_HEADERS` | HTTP headers for authentication | `Authorization=Bearer token123` |

**Formats**:
- Single header: `key=value`
- Multiple headers: `key1=value1,key2=value2`

### Performance Tuning

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `OTEL_EXPORTER_OTLP_TIMEOUT` | Request timeout (milliseconds) | `10000` | `30000` |
| `OTEL_EXPORTER_OTLP_COMPRESSION` | Compression algorithm | `none` | `gzip` |
| `OTEL_BSP_SCHEDULE_DELAY` | Batch span processor delay (ms) | `5000` | `10000` |
| `OTEL_BSP_MAX_QUEUE_SIZE` | Max queue size | `2048` | `4096` |
| `OTEL_BSP_MAX_EXPORT_BATCH_SIZE` | Max batch size | `512` | `1024` |

### Signal-Specific Exporters

| Variable | Description | Values |
|----------|-------------|--------|
| `OTEL_TRACES_EXPORTER` | Trace exporter | `otlp`, `none` |
| `OTEL_METRICS_EXPORTER` | Metrics exporter | `otlp`, `none` |
| `OTEL_LOGS_EXPORTER` | Logs exporter | `otlp`, `none` |

**Tip**: Set to `none` to disable a specific signal type.

### Context Propagation

| Variable | Description | Default |
|----------|-------------|---------|
| `OTEL_PROPAGATORS` | Propagators to use | `tracecontext,baggage` |

### Debugging

| Variable | Description | Values |
|----------|-------------|--------|
| `OTEL_LOG_LEVEL` | SDK log level | `none`, `error`, `warn`, `info`, `debug` |

---

## Advanced Configuration

### 1. Custom Resource Attributes

Add rich metadata to your telemetry:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_SERVICE_NAME": "claude-code",
    "OTEL_RESOURCE_ATTRIBUTES": "deployment.environment=production,user.team=backend,user.id=john.doe@company.com,project.name=payment-service,project.repository=github.com/company/payment-service,ai.tool.version=1.5.0"
  }
}
```

### 2. Multiple Endpoints (HTTP Protocol)

For HTTP protocol with different endpoints per signal:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "http/protobuf",
    "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "http://collector.company.com:4318/v1/traces",
    "OTEL_EXPORTER_OTLP_METRICS_ENDPOINT": "http://collector.company.com:4318/v1/metrics",
    "OTEL_EXPORTER_OTLP_LOGS_ENDPOINT": "http://collector.company.com:4318/v1/logs"
  }
}
```

### 3. Performance Optimization

For high-volume usage:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_EXPORTER_OTLP_COMPRESSION": "gzip",
    "OTEL_EXPORTER_OTLP_TIMEOUT": "30000",
    "OTEL_BSP_SCHEDULE_DELAY": "10000",
    "OTEL_BSP_MAX_QUEUE_SIZE": "4096",
    "OTEL_BSP_MAX_EXPORT_BATCH_SIZE": "1024"
  }
}
```

### 4. Project-Specific Configuration

Override settings per project:

**~/.claude/settings.json** (global):
```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_RESOURCE_ATTRIBUTES": "user.team=engineering"
  }
}
```

**/path/to/project/.claude/settings.local.json** (project-specific):
```json
{
  "env": {
    "OTEL_RESOURCE_ATTRIBUTES": "user.team=engineering,project.name=payment-api,deployment.environment=production"
  }
}
```

### 5. Disable Telemetry Temporarily

To temporarily disable without removing configuration:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "0"
  }
}
```

Or via command line:
```bash
# Disable for one session
export CLAUDE_CODE_ENABLE_TELEMETRY=0
claude

# Re-enable
unset CLAUDE_CODE_ENABLE_TELEMETRY
claude
```

---

## Remote Collector Setup

### Connecting to a Remote Collector

Your organization may host a centralized collector. Replace `localhost` with the actual hostname/IP:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "https://otel-collector.company.com:4317",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "grpc",
    "OTEL_SERVICE_NAME": "claude-code",
    "OTEL_EXPORTER_OTLP_HEADERS": "Authorization=Bearer YOUR_API_KEY"
  }
}
```

### TLS/HTTPS Configuration

For secure connections:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "https://otel-collector.company.com:4317",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "grpc",
    "OTEL_EXPORTER_OTLP_CERTIFICATE": "/path/to/ca-cert.pem"
  }
}
```

### Behind Corporate Proxy

If behind a corporate proxy:

```json
{
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://otel-collector.company.com:4317",
    "HTTP_PROXY": "http://proxy.company.com:8080",
    "HTTPS_PROXY": "http://proxy.company.com:8080",
    "NO_PROXY": "localhost,127.0.0.1"
  }
}
```

---

## Verification Steps

### 1. Check Claude Code Configuration

Verify that Claude Code has loaded your configuration:

```bash
# Start Claude Code with debug logging
export OTEL_LOG_LEVEL=debug
claude

# You should see OTEL initialization messages
```

### 2. Check Collector Logs

If you have access to the collector:

```bash
# Docker Compose deployment
docker-compose logs otel-collector | grep -i "received"

# Kubernetes deployment
kubectl logs -n monitoring deployment/otel-collector | grep -i "received"

# Look for:
# "Traces received: 10"
# "Metrics received: 25"
# "Logs received: 5"
```

### 3. Query Prometheus Metrics

Check if metrics are being scraped:

```bash
# List all Claude Code metrics
curl -s http://localhost:9090/api/v1/label/__name__/values | jq -r '.data[]' | grep claude_code

# Query specific metric
curl -s 'http://localhost:9090/api/v1/query?query=ai_dev_insight_requests_total' | jq
```

### 4. View in Grafana

1. Open Grafana at http://localhost:3001
2. Navigate to **Dashboards** → **AI Dev Tools** folder
3. Open **Telemetry Overview** dashboard
4. Verify data is appearing in panels

### 5. Test with Sample Request

Send a test request through Claude Code:

```bash
# Open Claude Code
claude

# Run any command
> help

# Check if telemetry was sent
# (Check collector logs or Grafana dashboards)
```

---

## Troubleshooting

### No Data Appearing in Dashboards

**Symptoms**: Grafana dashboards are empty, no metrics in Prometheus.

**Check 1: Telemetry Enabled**
```bash
# Verify setting
cat ~/.claude/settings.json | grep TELEMETRY

# Should show:
# "CLAUDE_CODE_ENABLE_TELEMETRY": "1"
```

**Check 2: Collector Reachable**
```bash
# Test gRPC endpoint
grpcurl -plaintext localhost:4317 list

# Test HTTP endpoint
curl -v http://localhost:4318/v1/traces
# Should return: 405 Method Not Allowed (this is expected - it means the endpoint is up)
```

**Check 3: Firewall/Network**
```bash
# Test connection
telnet localhost 4317
# or
nc -zv localhost 4317

# Should connect successfully
```

**Check 4: Collector Logs**
```bash
docker-compose logs otel-collector --tail=50

# Look for errors like:
# - "connection refused"
# - "endpoint not found"
# - "authentication failed"
```

### Permission Errors

**Symptoms**: `Error: EACCES: permission denied, open '/Users/username/.claude/settings.json'`

**Solution**:
```bash
# Fix file permissions
chmod 644 ~/.claude/settings.json

# Fix directory permissions
chmod 755 ~/.claude
```

### Collector Not Reachable

**Symptoms**: `Error: Failed to connect to OTLP collector`

**Check 1: Collector Running**
```bash
docker-compose ps otel-collector
# Should show "Up"
```

**Check 2: Port Binding**
```bash
docker-compose ps
# Look for: 0.0.0.0:4317->4317/tcp
```

**Check 3: Start Collector**
```bash
# If not running
docker-compose up -d otel-collector

# Check logs
docker-compose logs -f otel-collector
```

**Check 4: Test Endpoint**
```bash
# gRPC (4317)
grpcurl -plaintext localhost:4317 list

# HTTP (4318)
curl http://localhost:4318/v1/metrics -X POST \
  -H "Content-Type: application/json" \
  -d '{}'
# Should return error (expected), but confirms endpoint is up
```

### Authentication Failures

**Symptoms**: `Error: Unauthorized (401)` or `Error: Forbidden (403)`

**Check Header Format**:
```json
{
  "env": {
    "OTEL_EXPORTER_OTLP_HEADERS": "Authorization=Bearer YOUR_TOKEN"
  }
}
```

**Common Mistakes**:
- Missing `Bearer` prefix
- Extra spaces in header value
- Expired token
- Wrong token for environment

**Test with curl**:
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://collector.company.com:4318/v1/traces
```

### High Latency / Performance Impact

**Symptoms**: Claude Code feels slower with telemetry enabled.

**Solution 1: Enable Compression**
```json
{
  "env": {
    "OTEL_EXPORTER_OTLP_COMPRESSION": "gzip"
  }
}
```

**Solution 2: Increase Batch Delay**
```json
{
  "env": {
    "OTEL_BSP_SCHEDULE_DELAY": "10000"
  }
}
```

**Solution 3: Reduce Queue Size**
```json
{
  "env": {
    "OTEL_BSP_MAX_QUEUE_SIZE": "1024"
  }
}
```

### Wrong Endpoint Protocol

**Symptoms**: `Error: Protocol mismatch`

**Cause**: Using gRPC endpoint with HTTP protocol or vice versa.

**Solution**:
```json
{
  "env": {
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "grpc"
  }
}
```

**Port Convention**:
- Port `4317`: gRPC protocol
- Port `4318`: HTTP protocol

### JSON Syntax Errors

**Symptoms**: `Error: Unexpected token in JSON`

**Common Mistakes**:
- Missing comma between key-value pairs
- Trailing comma after last item
- Unescaped quotes in values

**Validate JSON**:
```bash
# macOS/Linux
cat ~/.claude/settings.json | python -m json.tool

# Or use online validator
# https://jsonlint.com/
```

### Environment Variable Not Working

**Symptoms**: Configuration seems correct but telemetry not working.

**Check Priority**:
1. Command-line environment variables override settings.json
2. Project-specific settings override global settings

**Debug**:
```bash
# Check environment variables
env | grep OTEL

# Unset conflicting variables
unset OTEL_EXPORTER_OTLP_ENDPOINT
unset CLAUDE_CODE_ENABLE_TELEMETRY
```

### Data Not Showing in Specific Dashboard

**Check 1: Time Range**
- Ensure Grafana time range includes when you sent data
- Default: Last 6 hours
- Change to: Last 30 minutes

**Check 2: Filters**
- Check dashboard variable filters at top
- Reset filters to "All"

**Check 3: Metrics Exist**
- Go to Explore → Prometheus
- Query: `{__name__=~"ai_dev_insight.*"}`
- Verify metrics exist

---

## Best Practices

### Security

1. **Never commit settings.json to git**:
   ```bash
   # Add to .gitignore
   echo ".claude/settings.json" >> .gitignore
   echo ".claude/settings.local.json" >> .gitignore
   ```

2. **Use environment variables for sensitive data**:
   ```bash
   # Store token in environment
   export OTEL_API_TOKEN="your-secret-token"
   ```

   ```json
   {
     "env": {
       "OTEL_EXPORTER_OTLP_HEADERS": "Authorization=Bearer ${OTEL_API_TOKEN}"
     }
   }
   ```

3. **Regularly rotate API tokens**

### Performance

1. **Enable compression for remote collectors**:
   ```json
   {
     "env": {
       "OTEL_EXPORTER_OTLP_COMPRESSION": "gzip"
     }
   }
   ```

2. **Use gRPC for better performance** (vs HTTP)

3. **Tune batch settings for your usage**:
   - High volume: Increase batch size
   - Low volume: Decrease batch delay

### Monitoring

1. **Set up alerts** for collector connectivity issues
2. **Monitor your token usage** in Grafana dashboards
3. **Review error rates** weekly

---

## Support

- **Claude Code Documentation**: https://docs.anthropic.com/claude/docs
- **OpenTelemetry Specification**: https://opentelemetry.io/docs/specs/otel/
- **This Project**: See main [README.md](../../README.md)

---

**Version**: 1.0.0
**Last Updated**: 2025-01-07
**Compatible with**: Claude Code latest version
