# Loki Logs Guide

Reference for querying logs using LogQL in the OpenTelemetry Demo application. Logs are collected from Docker containers via Alloy and stored in Loki.

## Table of Contents

- [LogQL Basics](#logql-basics)
- [Available Labels](#available-labels)
- [Common Query Patterns](#common-query-patterns)
- [Log Parsing & Filtering](#log-parsing--filtering)
- [Aggregations & Metrics](#aggregations--metrics)

## LogQL Basics

LogQL queries consist of:
1. **Log stream selector** - Select log streams using labels
2. **Log pipeline** - Parse and filter log lines (optional)

### Basic Syntax

```logql
{<label>=<value>, ...}
```

### Label Matching Operators
- `=` - Exact match
- `!=` - Not equal
- `=~` - Regex match
- `!~` - Regex not match

### Example Queries

```logql
# All logs from checkout service
{service_name="checkout"}

# Multiple labels
{service_name="frontend", container="frontend"}

# Regex matching
{service_name=~"checkout|payment"}

# Exclude services
{service_name!~"load-generator|image-provider"}
```

## Available Labels

Loki streams are labeled with the following:

### service_name

Primary label for filtering by service. Available values:

**Application Services:**
- `ad` - Advertisement service (Java)
- `cart` - Shopping cart service (.NET)
- `checkout` - Checkout service (Go)
- `email` - Email notification service (Ruby)
- `frontend` - Web frontend (TypeScript)
- `payment` - Payment processing service (JavaScript)
- `quote` - Shipping quote service (PHP)
- `recommendation` - Product recommendation service (Python)

**Infrastructure Services:**
- `alloy` - Grafana Alloy (log collector)
- `grafana` - Grafana dashboard server
- `jaeger` - Jaeger tracing backend
- `loki` - Loki log aggregation
- `otel-collector` - OpenTelemetry Collector
- `opensearch` - OpenSearch log storage
- `prometheus` - Prometheus metrics storage
- `tempo` - Tempo tracing storage
- `valkey-cart` - Redis/Valkey cache for cart

**Testing:**
- `load-generator` - Traffic generator (not recommended for analysis)

### container

Container name, typically matches service name:

```logql
{container="checkout"}
{container="frontend"}
```

### project

Project name for the deployment:

```logql
{project="opentelemetry-demo"}
```

### service

Alternative service identifier (legacy):

```logql
{service="checkout"}
```

## Common Query Patterns

### Service-Specific Logs

```logql
# Single service
{service_name="checkout"}

# Multiple services
{service_name=~"checkout|payment|cart"}

# Exclude services
{service_name!="load-generator"}
```

### Error & Warning Filtering

```logql
# Lines containing "error" (case-insensitive)
{service_name="checkout"} |~ "(?i)error"

# Lines containing "warn" or "warning"
{service_name="frontend"} |~ "(?i)warn(ing)?"

# HTTP 5xx errors
{service_name="frontend"} |~ "status.*5[0-9]{2}"

# Exception or error
{service_name="payment"} |~ "(?i)(exception|error)"

# Stack traces
{service_name="recommendation"} |~ "Traceback|at .*\\("
```

### HTTP Request Logs

```logql
# HTTP requests
{service_name="frontend"} |~ "HTTP|http"

# Specific HTTP method
{service_name="frontend"} |~ "POST|GET"

# HTTP status codes
{service_name="checkout"} |~ "status.*200"
{service_name="checkout"} |~ "status.*(4|5)[0-9]{2}"

# Specific endpoints
{service_name="frontend"} |~ "/cart|/checkout"
```

### Performance & Latency

```logql
# Slow requests (duration/latency mentions)
{service_name="product-catalog"} |~ "(?i)(duration|latency|took).*[0-9]+(ms|s)"

# Timeout errors
{service_name="checkout"} |~ "(?i)timeout"

# High response times
{service_name="frontend"} |~ "duration.*[5-9][0-9]{2}ms"
```

### Database & Cache Operations

```logql
# Redis/Valkey operations
{service_name="cart"} |~ "(?i)redis|valkey"

# Database queries
{service_name=~"product-reviews|accounting"} |~ "(?i)(query|sql|postgres)"

# Cache hits/misses
{service_name="recommendation"} |~ "(?i)cache.*(hit|miss)"
```

### gRPC Operations

```logql
# gRPC calls
{service_name="checkout"} |~ "(?i)grpc"

# gRPC methods
{service_name="cart"} |~ "AddItem|GetCart|EmptyCart"

# gRPC errors
{service_name="payment"} |~ "(?i)grpc.*error"
```

### Feature Flags

```logql
# Feature flag evaluations
{service_name!=""} |~ "(?i)feature.?flag"

# Specific flags
{service_name!=""} |~ "productCatalogFailure|adServiceFailure"

# Flag changes
{service_name!=""} |~ "(?i)flag.*(enabled|disabled|on|off)"
```

### Service Dependencies & Communication

```logql
# Service-to-service calls
{service_name="checkout"} |~ "calling|requesting|sending"

# Connection issues
{service_name!=""} |~ "(?i)(connection|connect).*(failed|refused|timeout)"

# Retry attempts
{service_name!=""} |~ "(?i)retry|retrying"
```

### Business Events

```logql
# Order placement
{service_name="checkout"} |~ "(?i)order.*(placed|created|confirmed)"

# Payment processing
{service_name="payment"} |~ "(?i)payment.*(processed|charged|failed)"

# Email notifications
{service_name="email"} |~ "(?i)(email|notification).*(sent|delivered)"

# Product recommendations
{service_name="recommendation"} |~ "(?i)recommend"
```

## Log Parsing & Filtering

### JSON Log Parsing

Many services output JSON logs. Parse with `| json`:

```logql
# Parse JSON and filter by field
{service_name="checkout"} | json | level="error"

# Parse and filter by multiple fields
{service_name="frontend"}
  | json
  | method="POST"
  | status="500"

# Extract specific fields
{service_name="checkout"}
  | json
  | line_format "{{.timestamp}} {{.level}} {{.message}}"
```

### Pattern Extraction

Extract values using patterns:

```logql
# Extract HTTP status
{service_name="frontend"}
  | pattern `status=<status>`
  | status >= 400

# Extract duration
{service_name="checkout"}
  | pattern `duration=<duration>ms`
  | duration > 500

# Extract user ID
{service_name="frontend"}
  | pattern `user_id=<user_id>`
  | user_id != ""
```

### Regular Expression Extraction

```logql
# Extract with named groups
{service_name="frontend"}
  | regexp `status=(?P<status>\d+)`
  | status >= 400

# Multiple extractions
{service_name="checkout"}
  | regexp `method=(?P<method>\w+).*status=(?P<status>\d+)`
  | method = "POST"
```

### Line Filters

```logql
# Contains (case-sensitive)
{service_name="checkout"} |= "error"

# Does not contain
{service_name="checkout"} != "debug"

# Regex match
{service_name="checkout"} |~ "error|warn"

# Regex not match
{service_name="checkout"} !~ "debug|trace"

# Chained filters
{service_name="frontend"}
  |= "HTTP"
  |~ "POST|PUT"
  != "200"
```

### Label Filters

Filter after parsing:

```logql
# Parse JSON then filter
{service_name="checkout"}
  | json
  | level="error"
  | method="POST"

# Multiple label conditions
{service_name="frontend"}
  | json
  | level=~"error|warn"
  | status>=400
```

### Formatting Output

```logql
# Format parsed fields
{service_name="checkout"}
  | json
  | line_format "{{.level}} - {{.message}}"

# Include original and parsed
{service_name="frontend"}
  | json
  | line_format "{{.timestamp}} [{{.service}}] {{.message}}"

# Conditional formatting
{service_name="checkout"}
  | json
  | line_format `{{ if eq .level "error" }}ERROR: {{.message}}{{ else }}{{.message}}{{ end }}`
```

## Aggregations & Metrics

### Count Operations

```logql
# Total log lines
count_over_time({service_name="checkout"}[5m])

# Error count
count_over_time({service_name="checkout"} |~ "(?i)error"[5m])

# Rate of log lines
rate({service_name="checkout"}[5m])

# Error rate
rate({service_name="checkout"} |~ "(?i)error"[5m])
```

### Aggregation by Label

```logql
# Count by service
sum by (service_name) (
  count_over_time({service_name!=""}[5m])
)

# Error rate by service
sum by (service_name) (
  rate({service_name!=""} |~ "(?i)error"[5m])
)
```

### Parsed Field Aggregations

```logql
# Average response time
avg_over_time(
  {service_name="frontend"}
  | json
  | unwrap duration [5m]
)

# Max response time
max_over_time(
  {service_name="checkout"}
  | json
  | unwrap duration [5m]
)

# Quantiles
quantile_over_time(0.95,
  {service_name="frontend"}
  | json
  | unwrap duration [5m]
)
```

### Error Percentage

```logql
# Error percentage
sum(rate({service_name="checkout"} |~ "(?i)error"[5m]))
/
sum(rate({service_name="checkout"}[5m]))
* 100
```

### Unique Value Counting

```logql
# Unique error messages
{service_name="checkout"}
  | json
  | level="error"
  | line_format "{{.message}}"
```

### Bytes Processing

```logql
# Bytes processed rate
rate({service_name="checkout"} | unwrap bytes [5m])

# Total bytes
sum_over_time({service_name="checkout"} | unwrap bytes [1h])
```

## Multi-Service Analysis

### Cross-Service Errors

```logql
# All application errors
{service_name=~"checkout|cart|payment|frontend"} |~ "(?i)error"

# Infrastructure service errors
{service_name=~"otel-collector|alloy|grafana"} |~ "(?i)error"
```

### Service Communication Tracing

```logql
# Checkout calling other services
{service_name="checkout"} |~ "(?i)(calling|requesting).*(cart|payment|shipping)"

# Services being called
{service_name=~"cart|payment|shipping"} |~ "(?i)request.from"
```

### Top Error Services

```logql
# Top 5 services by error count
topk(5,
  sum by (service_name) (
    count_over_time({service_name!=""} |~ "(?i)error"[5m])
  )
)
```

### Correlation with Trace IDs

```logql
# Logs for specific trace
{service_name!=""} |~ "trace_id.*abc123"

# Extract trace IDs from errors
{service_name="checkout"}
  |~ "(?i)error"
  | regexp `trace_id=(?P<trace_id>[a-f0-9]+)`
```

## Time-Based Analysis

### Recent Logs

```logql
# Last 5 minutes
{service_name="checkout"}[5m]

# Last hour
{service_name="checkout"}[1h]

# Last 24 hours
{service_name="checkout"}[24h]
```

### Rate Over Time

```logql
# Request rate over 5m windows
rate({service_name="frontend"} |~ "HTTP"[5m])

# Error spike detection
rate({service_name="checkout"} |~ "(?i)error"[5m]) > 10
```

### Comparing Time Ranges

```logql
# Current error rate
rate({service_name="checkout"} |~ "(?i)error"[5m])

# vs 1 hour ago (use Grafana's time shift feature)
```

## Useful Tips

### Case-Insensitive Matching

Always use `(?i)` for case-insensitive regex:

```logql
{service_name="checkout"} |~ "(?i)error"
```

### Escaping Special Characters

Escape regex special characters:

```logql
# Match literal dots and brackets
{service_name="frontend"} |~ "\\[error\\]"
```

### Performance Optimization

1. **Use specific labels first**: `{service_name="checkout"}` before filters
2. **Avoid broad regex**: Use `|=` for simple string matching before `|~`
3. **Limit time ranges**: Shorter ranges = faster queries
4. **Filter early**: Apply filters before parsing/unwrapping

```logql
# Good: Filter first, then parse
{service_name="checkout"} |= "error" | json

# Less efficient: Parse everything
{service_name="checkout"} | json | level="error"
```

### Combining with Metrics & Traces

Use logs to:
1. Find trace IDs: `{service_name="checkout"} |~ "trace_id"`
2. Investigate metric anomalies: Check logs during high error rates
3. Root cause analysis: Correlate errors across logs, metrics, and traces
