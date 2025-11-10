# Security Policy

## Overview

The AI Development Insight Stack takes security seriously. This document outlines our security practices, known limitations, and guidelines for production deployments.

## Reporting Security Vulnerabilities

If you discover a security vulnerability, please report it responsibly:

1. **DO NOT** open a public GitHub issue
2. Email security concerns to the repository maintainer
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

**Response Timeline:**
- **Initial Response**: Within 48 hours
- **Status Update**: Within 7 days
- **Fix Timeline**: Critical issues within 30 days, others within 90 days

## Security Features

### Privacy-First Design (GDPR Compliant)

The stack implements privacy protection by default:

- **User ID Hashing**: All `user.id` attributes are automatically hashed using SHA-256 before storage
- **PII Removal**: The following attributes are automatically deleted:
  - `user.name` - Removed to prevent name exposure
  - `http.user_agent` - Removed to prevent fingerprinting
- **Data Retention**: Configurable retention periods (default: 15-31 days)

**Configuration Location**: `configs/otel/collector-config.yaml` (lines 59-76)

### Secure Defaults

- All sensitive configuration in environment variables
- `.env` files excluded from version control
- No credentials in code or configuration files
- Pinned dependency versions for reproducibility

## Known Security Limitations

### Development vs. Production

The default configuration is **optimized for local development** and includes security trade-offs:

| Feature | Development Default | Production Recommendation |
|---------|-------------------|--------------------------|
| **TLS/SSL** | Disabled (HTTP) | **REQUIRED** - Enable TLS |
| **Authentication** | None | **REQUIRED** - Enable auth |
| **Grafana Password** | admin/admin | **REQUIRED** - Change immediately |
| **Network Exposure** | 0.0.0.0 (all interfaces) | **RECOMMENDED** - Restrict to internal network |
| **Debug Logging** | Enabled | **RECOMMENDED** - Disable or reduce |

### Services Without Authentication

The following services are exposed **WITHOUT** authentication by default:

1. **Prometheus** (`:9090`) - Metrics query interface
2. **Loki** (`:3100`) - Log query API
3. **Tempo** (`:3200`) - Trace query API
4. **OTEL Collector** (`:4317`, `:4318`) - Telemetry ingestion

**Production Impact**: These services should NOT be exposed to the public internet.

## Production Security Checklist

### Pre-Deployment (CRITICAL)

- [ ] **Change Grafana admin password** (set `GRAFANA_ADMIN_PASSWORD` in `.env`)
- [ ] **Enable TLS/SSL** for all services
- [ ] **Configure authentication** for Prometheus, Loki, Tempo
- [ ] **Restrict network access** (use firewall rules or security groups)
- [ ] **Review and rotate** any API keys (OpenAI, etc.)
- [ ] **Configure secure backup strategy** for persistent volumes
- [ ] **Disable debug logging** in OTEL Collector
- [ ] **Update Docker images** to latest stable versions
- [ ] **Run security validation**: `bash scripts/validate-security.sh`

### Network Security

- [ ] Place stack behind VPN or internal network
- [ ] Use security groups/firewall rules to limit access:
  - Grafana (`:3001`) - Authenticated users only
  - OTEL Collector (`:4317`, `:4318`) - Internal AI tools only
  - Prometheus/Loki/Tempo - Internal/monitoring systems only
- [ ] Consider using reverse proxy (nginx, Traefik) with authentication
- [ ] Enable HTTPS with valid certificates

### Configuration Hardening

- [ ] Disable OTEL Collector debug exporter (remove `logging` from exporters)
- [ ] Set Loki `auth_enabled: true` and configure authentication
- [ ] Enable Prometheus `--web.enable-admin-api=false` flag
- [ ] Set `insecure: false` in OTEL exporter configurations
- [ ] Review and minimize retention periods if not needed
- [ ] Bind services to localhost or specific IPs (not 0.0.0.0)

### Operational Security

- [ ] **Regular Updates**: Check for security updates monthly
- [ ] **Dependency Scanning**: Run `npm audit` and `pip-audit` regularly
- [ ] **Log Monitoring**: Monitor for suspicious access patterns
- [ ] **Backup Testing**: Verify backups can be restored
- [ ] **Incident Response Plan**: Document steps for security incidents

### Compliance (If Applicable)

- [ ] **GDPR**: Verify user ID hashing is enabled (default)
- [ ] **SOC 2**: Implement audit logging and access controls
- [ ] **HIPAA**: Add encryption at rest and additional access controls (NOT recommended without major work)
- [ ] **PCI DSS**: Never store payment card data in telemetry

## TLS Configuration

### Generate Self-Signed Certificates (Development)

```bash
mkdir -p ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/key.pem -out ssl/cert.pem \
  -subj "/CN=localhost"
```

### Production TLS Recommendations

For production, use certificates from:
1. **Let's Encrypt** (free, automated)
2. **AWS Certificate Manager** (if using AWS)
3. **Commercial CA** (DigiCert, Sectigo, etc.)

**OTEL Collector TLS Configuration:**
```yaml
# configs/otel/collector-config.yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
        tls:
          cert_file: /etc/otel/certs/server.crt
          key_file: /etc/otel/certs/server.key
          client_ca_file: /etc/otel/certs/ca.crt  # For mutual TLS
```

## Secrets Management

### Environment Variables

**DO**:
- Store sensitive values in `.env` (never commit to Git)
- Use strong, randomly generated passwords (min 16 characters)
- Rotate credentials quarterly
- Use different credentials per environment

**DON'T**:
- Hardcode credentials in configuration files
- Share credentials in chat/email
- Use default passwords in production
- Commit `.env` files to version control

### API Key Security

```bash
# Generate strong password
openssl rand -base64 32

# .env file
GRAFANA_ADMIN_PASSWORD=$(openssl rand -base64 32)
OPENAI_API_KEY=sk-...  # Never commit!
```

## Dependency Security

### Automated Scanning

```bash
# Python dependencies
cd bridges/generic-otlp/python
pip install pip-audit
pip-audit -r requirements.txt

# Node.js dependencies
cd bridges/generic-otlp/nodejs
npm audit
npm audit fix

# Docker images
docker scout cves otel/opentelemetry-collector-contrib:0.106.0
```

### Update Policy

- **Critical vulnerabilities**: Patch within 7 days
- **High vulnerabilities**: Patch within 30 days
- **Medium/Low**: Address in next release

## Security Audit Summary

**Last Audit**: January 2025
**Security Posture**: GOOD for development, REQUIRES HARDENING for production

**Key Findings:**
- ✅ **P0 (Critical)**: None - No exposed credentials or plaintext PII
- ⚠️ **P1 (High)**: 4 findings - Authentication, TLS, default passwords, network exposure
- ⚠️ **P2 (Medium)**: 4 findings - Debug logging, dependencies, secrets management, rate limiting
- ℹ️ **P3 (Low)**: 4 findings - Documentation, health checks, shell scripts

**Production Readiness**: Stack is ready for production deployment after addressing P1 findings (authentication, TLS configuration, password changes, network hardening).

## Monitoring Security Events

Monitor these indicators:

1. **Failed authentication attempts** - Grafana login failures
2. **Unusual access patterns** - Spikes in API requests
3. **Large data exports** - Unusual query patterns
4. **Resource exhaustion** - Potential DoS attacks

## Additional Resources

- [OpenTelemetry Security](https://opentelemetry.io/docs/concepts/security/)
- [Grafana Security](https://grafana.com/docs/grafana/latest/administration/security/)
- [Prometheus Security](https://prometheus.io/docs/operating/security/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)

---

**Last Updated**: January 2025
**Version**: 1.0.0
