# Node.js/TypeScript OTLP Client - Project Structure

Complete production-ready Node.js/TypeScript SDK for sending AI tool telemetry to the AI Development Insight Stack.

## Directory Structure

```
bridges/generic-otlp/nodejs/
├── src/                          # TypeScript source files
│   ├── otlpClient.ts            # Main OTLP client implementation
│   └── example.ts               # Comprehensive usage examples
│
├── dist/                         # Compiled JavaScript (generated)
│   ├── otlpClient.js            # Compiled client
│   ├── otlpClient.d.ts          # TypeScript definitions
│   ├── example.js               # Compiled examples
│   └── *.map                    # Source maps for debugging
│
├── node_modules/                 # Dependencies (generated)
│
├── package.json                  # npm package configuration
├── tsconfig.json                 # TypeScript configuration
│
├── README.md                     # Complete documentation
├── QUICKSTART.md                 # 5-minute quick start guide
├── CHANGELOG.md                  # Version history
├── PROJECT_STRUCTURE.md          # This file
│
├── .env.example                  # Environment variable template
├── .gitignore                    # Git ignore rules
└── .npmignore                    # npm publish ignore rules
```

## File Details

### Source Files (src/)

#### `otlpClient.ts` (740+ lines)
**Purpose**: Main OTLP client implementation with full OpenTelemetry support

**Features**:
- Complete OpenTelemetry SDK setup (traces, metrics, logs)
- OTLP gRPC exporter configuration
- TypeScript interfaces for all data structures
- Production-ready error handling
- Graceful shutdown
- Configurable resource attributes
- Debug mode support

**Key Classes**:
- `OTLPClient`: Main client class with full API

**Key Methods**:
- `initialize()`: Setup OpenTelemetry SDK
- `trackCompletion()`: Track AI completions
- `trackTokens()`: Track token usage
- `trackCost()`: Track costs
- `trace()`: Create custom spans
- `log()`: Send structured logs
- `shutdown()`: Graceful cleanup

**TypeScript Interfaces**:
- `OTLPClientConfig`: Client configuration
- `CompletionParams`: AI completion parameters
- `TokenParams`: Token tracking parameters
- `CostParams`: Cost tracking parameters

#### `example.ts` (370+ lines)
**Purpose**: Comprehensive examples demonstrating all features

**Examples Included**:
1. Basic completion tracking
2. Multiple completions with different models
3. Token tracking only
4. Cost tracking only
5. Custom trace spans (nested)
6. Logging at all severity levels
7. Error handling and recovery
8. Session tracking (multi-message)

**Features**:
- Environment variable configuration
- Detailed console output
- Error handling examples
- Graceful shutdown handling

### Configuration Files

#### `package.json`
**Purpose**: npm package configuration

**Key Features**:
- ES modules support (`"type": "module"`)
- All OpenTelemetry dependencies
- Build, run, example scripts
- TypeScript configuration
- Package metadata

**Dependencies** (13 packages):
- `@opentelemetry/api`: Core API
- `@opentelemetry/api-logs`: Logs API
- `@opentelemetry/sdk-node`: Node SDK
- `@opentelemetry/exporter-*-otlp-grpc`: OTLP exporters
- `@opentelemetry/resources`: Resource attributes
- `@opentelemetry/semantic-conventions`: Standard attributes

**Dev Dependencies**:
- `typescript`: 5.5.3
- `@types/node`: 20.14.10

**Scripts**:
- `npm run build`: Compile TypeScript
- `npm run start`: Build and run example
- `npm run example`: Build and run example
- `npm run clean`: Remove build artifacts
- `npm run rebuild`: Clean and rebuild
- `npm run watch`: Watch mode for development

#### `tsconfig.json`
**Purpose**: TypeScript compiler configuration

**Key Settings**:
- Target: ES2022
- Module: ESNext (ES modules)
- Strict mode: Enabled (all checks)
- Source maps: Enabled
- Declaration files: Generated (.d.ts)
- Output directory: ./dist

**Strict Checks Enabled**:
- `strict: true`
- `noImplicitAny: true`
- `strictNullChecks: true`
- `noUnusedLocals: true`
- `noUnusedParameters: true`
- `noImplicitReturns: true`

### Documentation Files

#### `README.md` (500+ lines)
**Purpose**: Complete documentation

**Sections**:
- Features overview
- Installation instructions
- Quick start guide
- Usage examples
- Configuration (env vars + programmatic)
- Resource attribute schema
- Complete API reference
- TypeScript type definitions
- 8 code examples
- Troubleshooting guide
- Integration patterns (Express.js, etc.)
- Performance considerations
- Security best practices

#### `QUICKSTART.md` (300+ lines)
**Purpose**: 5-minute getting started guide

**Sections**:
- Prerequisites checklist
- 6-step quick start
- Viewing data in Grafana
- Using in your application
- Troubleshooting common issues
- Integration patterns
- Support resources

#### `CHANGELOG.md`
**Purpose**: Version history and release notes

**Content**:
- Version 1.0.0 release notes
- Features list
- Configuration details
- Dependencies
- Requirements
- Planned future features

#### `PROJECT_STRUCTURE.md` (this file)
**Purpose**: Project organization documentation

### Other Files

#### `.env.example`
**Purpose**: Environment variable template

**Variables**:
- `OTLP_ENDPOINT`: Collector endpoint
- `SERVICE_NAME`: Service identifier
- `AI_TOOL_NAME`: Tool name (claude-code, etc.)
- `AI_TOOL_PROVIDER`: Provider (anthropic, etc.)
- `USER_ID`: User identifier
- `PROJECT_NAME`: Project name
- `ENVIRONMENT`: Deployment environment
- `DEBUG`: Enable debug logging

#### `.gitignore`
**Purpose**: Git ignore rules

**Excludes**:
- `node_modules/`
- `dist/` (build output)
- `.env` files
- IDE files
- Logs
- Coverage reports

#### `.npmignore`
**Purpose**: npm publish ignore rules

**Excludes**:
- Source files (only ship compiled JS)
- Tests
- Documentation
- CI/CD configs

## Build Output (dist/)

Generated by `npm run build`:

- `otlpClient.js`: Compiled client (ES modules)
- `otlpClient.d.ts`: TypeScript type definitions
- `otlpClient.js.map`: Source map for debugging
- `example.js`: Compiled example
- `example.d.ts`: Example type definitions
- `example.js.map`: Example source map

## Key Features by File

### otlpClient.ts
- Full OpenTelemetry SDK integration
- OTLP gRPC exporters (traces, metrics, logs)
- TypeScript type safety
- Resource attribute management
- Automatic batching and compression
- Memory limiting
- Retry logic
- Graceful error handling
- Debug mode
- Environment variable support

### example.ts
- 8 comprehensive examples
- Real-world usage patterns
- Error handling demonstrations
- Session tracking example
- Environment configuration
- Detailed output logging
- Connection error guidance

## Usage Workflows

### Development Workflow
1. Edit source files in `src/`
2. Run `npm run build` to compile
3. Run `npm run example` to test
4. Check `dist/` for compiled output

### Testing Workflow
1. Start AI Development Insight Stack
2. Run `npm run example`
3. View telemetry in Grafana
4. Check traces, metrics, logs

### Integration Workflow
1. Install: `npm install`
2. Import: `import { OTLPClient } from './otlpClient.js'`
3. Configure: Set env vars or config object
4. Initialize: `await client.initialize()`
5. Track: Use `trackCompletion()`, etc.
6. Shutdown: `await client.shutdown()`

## Dependencies

### Runtime Dependencies (13)
All from `@opentelemetry/*` namespace:
- Core APIs (api, api-logs)
- SDKs (sdk-node, sdk-metrics, sdk-logs, sdk-trace-*)
- Exporters (OTLP gRPC)
- Resources and conventions

### Development Dependencies (2)
- TypeScript 5.5.3
- Node.js types 20.14.10

### Peer Dependencies
- Node.js >= 18.0.0
- npm >= 9.0.0

## Code Statistics

- **Total Lines**: ~1,200 (excluding node_modules)
- **TypeScript Source**: ~740 lines (otlpClient.ts) + ~370 lines (example.ts)
- **Documentation**: ~800 lines (README + QUICKSTART + CHANGELOG)
- **Configuration**: ~200 lines (package.json, tsconfig.json, .env.example)
- **Type Definitions**: 100% coverage
- **JSDoc Comments**: Comprehensive

## Resource Attributes Schema

Follows the schema defined in `configs/otel/collector-config.yaml`:

### Required
- `service.name`
- `ai.tool.name`

### Recommended
- `ai.tool.provider`
- `ai.tool.version`
- `user.id` (hashed by collector)
- `user.team`
- `project.name`
- `project.repository`
- `deployment.environment`

### Cost Tracking
- `ai.cost.model`
- `ai.cost.input_tokens`
- `ai.cost.output_tokens`
- `ai.cost.total_cost`

### Optional
- `ai.completion.type`
- `ai.completion.latency_ms`
- `ai.request.id`
- `session.id`

## Testing the Build

```bash
# Clean build
npm run clean
npm install
npm run build

# Verify compiled files
ls -lh dist/

# Test execution (requires stack running)
npm run example
```

## Production Deployment

### Option 1: Copy to Project
```bash
cp -r bridges/generic-otlp/nodejs /your/project/packages/otlp-client
cd /your/project/packages/otlp-client
npm install
npm run build
```

### Option 2: npm Package
```bash
# Publish to npm registry
npm publish

# Install in other projects
npm install @ai-dev-insight/otlp-client
```

### Option 3: Local npm Link
```bash
# In this directory
npm link

# In your project
npm link @ai-dev-insight/otlp-client
```

## Maintenance

### Adding New Features
1. Update `src/otlpClient.ts` with new methods
2. Add TypeScript interfaces for new parameters
3. Update `src/example.ts` with usage examples
4. Document in README.md
5. Add to CHANGELOG.md
6. Rebuild: `npm run rebuild`

### Updating Dependencies
```bash
# Check for updates
npm outdated

# Update all dependencies
npm update

# Rebuild and test
npm run rebuild
npm run example
```

### Version Bumping
```bash
# Update version in package.json
npm version patch  # 1.0.0 -> 1.0.1
npm version minor  # 1.0.0 -> 1.1.0
npm version major  # 1.0.0 -> 2.0.0

# Update CHANGELOG.md
# Tag release
git tag v1.0.1
git push origin v1.0.1
```

## Support and Resources

- **Main Documentation**: README.md
- **Quick Start**: QUICKSTART.md
- **Examples**: src/example.ts
- **API Reference**: README.md#api-reference
- **OpenTelemetry Docs**: https://opentelemetry.io/docs/instrumentation/js/
- **OTLP Protocol**: https://opentelemetry.io/docs/specs/otlp/

## License

MIT License - See repository LICENSE file

---

**Version**: 1.0.0
**Last Updated**: 2025-11-07
**Maintainer**: AI Development Insight Stack Team
