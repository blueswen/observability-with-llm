# TraceQL Query Patterns

Tempo TraceQL reference for distributed tracing analysis.

## Core Concepts

- **Trace**: Complete request journey (multiple spans)
- **Span**: Single operation (has duration, status, attributes)
- **Intrinsics**: Built-in fields (duration, name, status, kind)
- **Attributes**: Custom metadata on spans
- **Resource**: Service-level attributes

## Intrinsic Fields

```traceql
duration        # Span duration (nanoseconds)
name            # Span operation name
status          # ok, error, unset
kind            # server, client, producer, consumer, internal
traceDuration   # Total trace duration
rootName        # Root span name
rootServiceName # Entry service name
```

## Basic Span Selection

```traceql
# All traces
{}

# Specific service
{service.name="checkout"}

# Specific operation
{name="GET /api/products"}

# Error spans
{status=error}

# Span kind
{kind="server"}

# Multiple conditions
{service.name="api" && status=error && kind="server"}

# OR logic
{service.name="api" || service.name="web"}

# Negation
{service.name!="internal"}
```

## Duration Filtering

```traceql
# Slow spans (>1s)
{duration > 1s}

# Fast spans
{duration < 100ms}

# Duration range
{duration >= 500ms && duration <= 2s}

# Slow traces (end-to-end)
{traceDuration > 5s}

# Combine with service
{service.name="checkout" && duration > 1s}
```

**Units**: `ns`, `ms`, `s`, `m`, `h`

## Attribute Filtering

```traceql
# HTTP attributes
{http.status_code=500}
{http.method="POST"}
{http.route="/api/checkout"}

# User tracking
{user.id="12345"}
{session.id="sess_abc"}

# Error detection
{error=true}

# Custom attributes
{deployment.environment="production"}
{feature.flag="new_ui"}

# Attribute exists
{http.status_code != nil}

# String contains (regex)
{http.url=~".*checkout.*"}
{error.message=~".*timeout.*"}
```

## Resource Attributes

```traceql
# Service-level filtering
{resource.service.name="api"}
{resource.service.namespace="production"}
{resource.service.version="v1.2.3"}

# Infrastructure
{resource.host.name="server-01"}
{resource.container.name="api-pod-123"}
{resource.k8s.namespace="prod"}

# Combined
{
  resource.service.name="checkout" &&
  resource.deployment.environment="production" &&
  resource.service.version=~"v2\\..*"
}
```

## Aggregations

```traceql
# Count spans
count({service.name="api"})

# Count by attribute
count() by(service.name)
count() by(http.status_code)

# Duration statistics
avg(duration) by(service.name)
max(duration) by(name)
min(duration) by(http.route)

# Percentiles
quantile(duration, 0.50) by(service.name)  # p50
quantile(duration, 0.95) by(service.name)  # p95
quantile(duration, 0.99) by(service.name)  # p99

# Histogram
histogram(duration) by(service.name)

# Rate
rate() by(service.name)
rate({status=error}) by(service.name)
```

## Common Patterns

### Error Investigation
```traceql
# All errors
{status=error}

# Service-specific errors
{service.name="payment" && status=error}

# HTTP errors
{http.status_code >= 500}
{http.status_code=~"5.."}

# Exception types
{exception.type="NullPointerException"}
{error.type="DatabaseError"}

# Error with slow duration
{status=error && duration > 1s}
```

### Performance Analysis
```traceql
# Slow operations
{duration > 2s}

# Slow database queries
{name=~".*SELECT.*" && duration > 500ms}

# Slow API endpoints
{kind="server" && http.route != nil && duration > 1s}

# p95 by endpoint
quantile(duration, 0.95) by(http.route)

# Slowest operations in traces
{traceDuration > 5s}
```

### Service Dependencies
```traceql
# Calls to downstream
{kind="client" && peer.service="database"}

# External API calls
{kind="client" && http.url=~"https://external\\..*"}

# Database operations
{db.system="postgresql"}
{db.system="redis"}
{db.operation="SELECT"}

# Message queue
{messaging.system="kafka"}
{messaging.operation="publish"}
```

### User Journey
```traceql
# Specific user
{user.id="12345"}

# Session tracking
{session.id="sess_abc"}

# Feature flags
{feature.flag="new_checkout"}

# Order tracking
{order.id="ORD-789"}
```

## Structural Queries

```traceql
# Root spans (entry points)
{parent.span.id = nil}

# Spans with specific parent
{parent.service.name="api"}

# Specific parent operation
{parent.name="processOrder"}

# Trace-level filtering
{rootName="POST /api/orders"}
{rootServiceName="frontend"}
{rootServiceName="frontend" && traceDuration > 5s}
```


## Troubleshooting Queries

### High Error Rate
```traceql
# Current errors
{status=error}

# Errors by service
count({status=error}) by(service.name)

# Error types
count({status=error}) by(exception.type)

# Errors with context
{status=error && http.route="/api/checkout"}
```

### High Latency
```traceql
# Slow traces
{traceDuration > 5s}

# Slow spans by service
{duration > 1s} by(service.name)

# Slowest endpoints
{kind="server" && duration > 1s} by(http.route)

# p99 latency
quantile(duration, 0.99) by(service.name)
```

### Service Outages
```traceql
# Missing traces from service
# (Use absence in metrics, not TraceQL directly)

# Recent successful traces
{service.name="api" && status=ok}

# Check dependencies
{parent.service.name="failed-service"}
```

### Dependency Failures
```traceql
# Failed external calls
{kind="client" && status=error}

# Failed DB calls
{db.system != nil && status=error}

# Slow dependencies
{kind="client" && duration > 1s} by(peer.service)
```

## Correlation

### Traces → Logs
```
1. Get trace_id from TraceQL results
2. Use in LogQL: {job="api"} | json | trace_id="<id>"
```

### Traces → Metrics
```
1. Identify service.name and endpoint from trace
2. Query PromQL for same service/endpoint metrics
3. Compare trace duration vs metric p95
```

## Query Optimization

```traceql
# ✅ Good: Specific filters
{service.name="api" && http.status_code=500}

# ❌ Bad: Too broad
{}  # Returns all traces

# ✅ Good: Use intrinsics (indexed)
{duration > 1s && status=error}

# ✅ Good: Resource filters (indexed)
{resource.service.name="api"}

# ❌ Bad: Only custom attributes (may not be indexed)
{custom.field="value"}  # Slow without service filter

# ✅ Good: Reasonable time range (set in UI)
{service.name="api"}  # Last 1 hour

# ❌ Bad: Too wide time range
{service.name="api"}  # Last 30 days (slow)
```

## Quick Reference

| Pattern | Purpose | Example |
|---------|---------|---------|
| `{service.name="api"}` | Filter service | Basic filtering |
| `{status=error}` | Find errors | Error investigation |
| `{duration > 1s}` | Slow spans | Performance analysis |
| `{kind="client"}` | Outbound calls | Dependency mapping |
| `{http.status_code=500}` | HTTP errors | API debugging |
| `{traceDuration > 5s}` | Slow traces | End-to-end latency |
| `count() by(service.name)` | Span count | Traffic distribution |
| `quantile(duration, 0.95)` | p95 latency | Performance metrics |
| `{resource.service.version="v2"}` | Version filter | Deployment tracking |

## OpenTelemetry Semantic Conventions

### HTTP Spans
```traceql
http.method           # GET, POST, PUT, DELETE
http.status_code      # 200, 404, 500
http.url              # Full URL
http.route            # Pattern /api/users/:id
http.target           # /api/users/123
```

### Database Spans
```traceql
db.system             # postgresql, mysql, redis, mongodb
db.name               # Database name
db.statement          # SQL query (sanitized)
db.operation          # SELECT, INSERT, UPDATE
db.user               # Database username
```

### Messaging Spans
```traceql
messaging.system            # kafka, rabbitmq, sqs
messaging.destination       # Queue/topic name
messaging.operation         # publish, receive, process
messaging.message_id        # Message ID
```

### RPC Spans
```traceql
rpc.system        # grpc, thrift
rpc.service       # Service name
rpc.method        # Method name
rpc.grpc.status_code  # gRPC status
```

Reference OpenTelemetry docs for complete attribute list.
