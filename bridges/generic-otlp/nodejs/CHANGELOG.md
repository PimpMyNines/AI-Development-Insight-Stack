# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-11-07

### Added

- Initial release of Node.js/TypeScript OTLP client
- Full OpenTelemetry support (traces, metrics, logs)
- OTLP gRPC exporter with automatic batching
- TypeScript type definitions for all interfaces
- Helper functions:
  - `trackCompletion()`: Track AI completions with full telemetry
  - `trackTokens()`: Track token usage
  - `trackCost()`: Track costs
  - `trace()`: Create custom trace spans
  - `log()`: Send log entries
- Comprehensive example with 8 usage patterns
- Production-ready error handling and graceful shutdown
- Environment variable configuration support
- Resource attribute schema matching collector expectations
- Complete API documentation in README
- JSDoc comments for all public APIs

### Features

- **Traces**: Distributed tracing with nested spans
- **Metrics**: Counters for tokens, costs, and custom metrics
- **Logs**: Structured logging at multiple severity levels
- **Batching**: Automatic batching for efficiency (10s interval)
- **Compression**: gRPC compression enabled by default
- **Retries**: Automatic retry on failure with exponential backoff
- **Memory Limiting**: Built-in memory protection (512 MiB limit)
- **Privacy**: User ID hashing by collector (GDPR compliant)
- **Debug Mode**: Optional verbose logging for troubleshooting

### Configuration

- Endpoint: Default `http://localhost:4317` (customizable)
- Service name: Default `ai-dev-tool` (customizable)
- Tool identification: Defaults to Claude Code (customizable)
- User attribution: Configurable user ID, team, project
- Custom attributes: Support for additional attributes

### Examples

Eight comprehensive examples demonstrating:
1. Basic completion tracking
2. Multiple completions with different models
3. Token tracking only
4. Cost tracking only
5. Custom trace spans
6. Logging at different severity levels
7. Error handling
8. Session tracking

### Documentation

- Complete README with installation, usage, and troubleshooting
- API reference with TypeScript interfaces
- Configuration guide (environment variables and programmatic)
- Integration examples for Claude Code, GitHub Copilot, OpenAI
- Security best practices
- Performance considerations

### Dependencies

- `@opentelemetry/api`: ^1.9.0
- `@opentelemetry/api-logs`: ^0.52.1
- `@opentelemetry/core`: ^1.25.1
- `@opentelemetry/exporter-*-otlp-grpc`: ^0.52.1
- `@opentelemetry/sdk-*`: ^1.25.1 / ^0.52.1
- `@opentelemetry/resources`: ^1.25.1
- `@opentelemetry/semantic-conventions`: ^1.25.1

### Requirements

- Node.js >= 18.0.0
- npm >= 9.0.0
- AI Development Insight Stack running (OTLP collector)

## [Unreleased]

### Planned

- Unit tests with Jest
- Integration tests
- HTTP endpoint support (fallback from gRPC)
- Batch tracking for multiple completions
- Cost calculation helpers (model-specific pricing)
- Rate limiting for high-volume scenarios
- Metrics aggregation options
- Custom exporter plugins
- CLI tool for quick testing
- Performance benchmarks

---

[1.0.0]: https://github.com/your-org/ai-development-insight-stack/releases/tag/v1.0.0
