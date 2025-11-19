# OpenTelemetry Semantic Conventions

Standard attribute names for querying metrics, logs, and traces. Use these conventions when constructing queries to find expected data.

## Purpose

OpenTelemetry semantic conventions standardize attribute naming across services. Understanding these helps construct accurate queries.

**Use this guide**: When querying OTel-instrumented applications to know which attributes are available.

**Don't use this guide**: For instrumentation code (out of scope).

## General Attributes

### Service Identification
```
service.name                # Primary service identifier
service.namespace           # Logical grouping (e.g., "production", "staging")
service.version             # Deployment version
service.instance.id         # Unique instance identifier
```

**Query Usage**:
```promql
# PromQL
http_requests_total{service_name="api", service_namespace="production"}
```
```logql
# LogQL
{service_name="api", service_namespace="production"}
```
```traceql
# TraceQL
{resource.service.name="api" && resource.service.namespace="production"}
```

### Deployment Attributes
```
deployment.environment      # prod, staging, dev
cloud.provider              # aws, gcp, azure
cloud.region                # us-east-1, europe-west1
cloud.availability_zone     # us-east-1a
```

### Host & Container
```
host.name                   # Hostname
host.id                     # Unique host ID
container.name              # Container name
container.id                # Container ID
k8s.pod.name                # Kubernetes pod name
k8s.namespace.name          # Kubernetes namespace
k8s.deployment.name         # Deployment name
```

## HTTP Attributes

### Request
```
http.method                 # GET, POST, PUT, DELETE, PATCH
http.url                    # Full URL (https://api.example.com/users/123)
http.target                 # Path + query (/users/123?lang=en)
http.route                  # Route pattern (/users/:id)
http.scheme                 # http, https
http.host                   # Host header value
http.user_agent             # User agent string
```

### Response
```
http.status_code            # 200, 404, 500, etc.
http.response_content_length  # Response body size in bytes
```

### Server Span Attributes
```
http.server_name            # Server hostname
http.client_ip              # Client IP address
```

**Query Examples**:
```promql
# Error rate for specific endpoint
sum(rate(http_requests_total{http_route="/api/checkout", http_status_code=~"5.."}[5m]))
```
```logql
# Slow POST requests
{job="api"} | json | http_method="POST" | unwrap duration_ms | duration_ms > 1000
```
```traceql
# Failed checkout requests
{http.route="/api/checkout" && http.status_code >= 500}
```

## Database Attributes

### System
```
db.system                   # postgresql, mysql, mongodb, redis, cassandra
db.connection_string        # (Sanitized) connection string
db.user                     # Database username
```

### Database
```
db.name                     # Database name
db.statement                # SQL/query statement (sanitized, no values)
db.operation                # SELECT, INSERT, UPDATE, DELETE, etc.
```

### SQL-specific
```
db.sql.table                # Table name
```

### NoSQL-specific
```
db.mongodb.collection       # MongoDB collection
db.redis.database_index     # Redis DB index
db.cassandra.keyspace       # Cassandra keyspace
```

**Query Examples**:
```traceql
# Slow database queries
{db.system="postgresql" && duration > 500ms}

# Specific table operations
{db.system="postgresql" && db.operation="SELECT" && db.sql.table="users"}
```
```logql
# Database errors
{job="api"} |= "database" | json | db_system="postgresql" | level="error"
```

## RPC & gRPC Attributes

```
rpc.system                  # grpc, java_rmi, dotnet_wcf
rpc.service                 # Full service name
rpc.method                  # Method name
rpc.grpc.status_code        # 0=OK, 1=CANCELLED, 2=UNKNOWN, etc.
```

**Query Examples**:
```traceql
# gRPC errors
{rpc.system="grpc" && rpc.grpc.status_code != 0}

# Specific service calls
{rpc.system="grpc" && rpc.service="UserService" && rpc.method="GetUser"}
```

## Messaging Attributes

### System
```
messaging.system            # kafka, rabbitmq, sqs, sns, activemq
messaging.destination       # Queue/topic name
messaging.destination_kind  # queue, topic
messaging.operation         # publish, receive, process
```

### Message
```
messaging.message_id        # Message identifier
messaging.conversation_id   # Correlation/conversation ID
messaging.message_payload_size_bytes  # Message size
```

### Kafka-specific
```
messaging.kafka.partition   # Partition number
messaging.kafka.consumer_group  # Consumer group
messaging.kafka.message_key # Message key
```

**Query Examples**:
```traceql
# Kafka publish operations
{messaging.system="kafka" && messaging.operation="publish"}

# Slow message processing
{messaging.system="rabbitmq" && messaging.operation="process" && duration > 1s}
```
```promql
# Message rate by queue
sum by (messaging_destination) (rate(messaging_messages_total[5m]))
```

## Exception/Error Attributes

```
exception.type              # Exception class name
exception.message           # Exception message
exception.stacktrace        # Full stack trace
error                       # boolean: true if error occurred
```

**Query Examples**:
```logql
# Specific exception types
{job="api"} | json | exception_type="NullPointerException"
```
```traceql
# Errors with exceptions
{status=error && exception.type != nil}
```

## Network Attributes

```
net.transport               # ip_tcp, ip_udp, pipe, inproc
net.peer.name               # Remote hostname
net.peer.ip                 # Remote IP address
net.peer.port               # Remote port
net.host.name               # Local hostname
net.host.port               # Local port
```

## User/Session Attributes

```
enduser.id                  # User identifier
enduser.role                # User role
enduser.scope               # User scope/permissions
session.id                  # Session identifier
```

**Query Examples**:
```traceql
# Traces for specific user
{enduser.id="user_12345"}

# Session tracking
{session.id="sess_abc123"}
```

## Custom Business Attributes

While not standardized, common patterns:

```
order.id                    # Order identifier
transaction.id              # Transaction ID
cart.id                     # Shopping cart ID
product.id                  # Product identifier
feature.flag                # Feature flag name/value
experiment.variant          # A/B test variant
```

**Query Examples**:
```traceql
# Order journey
{order.id="ORD-123456"}

# Feature flag analysis
{feature.flag="new_checkout_flow"}
```

## Attribute Naming Patterns

### Dot Notation
OpenTelemetry uses dot notation: `service.name`, `http.method`, `db.system`

### Label Translation
In Prometheus/Loki, dots often become underscores:
- OTel: `http.status_code`
- Prometheus label: `http_status_code`
- Loki label: `http_status_code`

In TraceQL, use original dot notation:
- TraceQL: `http.status_code`

### Resource vs Span Attributes
- **Resource attributes**: Apply to entire service (e.g., `service.name`, `host.name`)
- **Span attributes**: Apply to specific operations (e.g., `http.method`, `db.statement`)

In TraceQL:
- Resource: `{resource.service.name="api"}`
- Span: `{http.method="POST"}`

## Query Pattern Reference

### Filter by Service
```promql
metric{service_name="api"}
```
```logql
{service_name="api"}
```
```traceql
{resource.service.name="api"}
```

### Filter by HTTP Endpoint
```promql
http_requests_total{http_route="/api/users"}
```
```logql
{job="api"} | json | http_route="/api/users"
```
```traceql
{http.route="/api/users"}
```

### Filter by Error Status
```promql
http_requests_total{http_status_code=~"5.."}
```
```logql
{job="api"} | json | http_status_code >= 500
```
```traceql
{http.status_code >= 500}
```

### Filter by Database Operation
```traceql
{db.system="postgresql" && db.operation="SELECT"}
```
```logql
{job="api"} | json | db_system="postgresql" | db_operation="SELECT"
```

## Common Query Combinations

### Service + Endpoint + Error
```promql
http_requests_total{
  service_name="api",
  http_route="/api/checkout",
  http_status_code=~"5.."
}
```
```traceql
{
  resource.service.name="api" &&
  http.route="/api/checkout" &&
  http.status_code >= 500
}
```

### Service + Database + Slow
```traceql
{
  resource.service.name="api" &&
  db.system="postgresql" &&
  duration > 500ms
}
```

### Environment + Version + Status
```promql
http_requests_total{
  deployment_environment="production",
  service_version="v2.1.0",
  http_status_code="500"
}
```

## Attribute Cardinality Warnings

### ❌ High Cardinality (Avoid as Labels)
- `user.id` - Millions of unique values
- `session.id` - Unique per session
- `trace.id` - Unique per request
- `http.url` - Full URLs with IDs
- `db.statement` - Unique queries

### ✅ Low Cardinality (Good for Labels)
- `service.name` - ~10-100 services
- `http.method` - 7 values (GET, POST, etc.)
- `http.status_code` - ~50 codes
- `http.route` - ~100 endpoints
- `deployment.environment` - 3-5 environments

**Rule**: Use high-cardinality values in span/log attributes, not in metric labels.

## Reference

Full OpenTelemetry semantic conventions: https://opentelemetry.io/docs/specs/semconv/

Check instrumentation library docs for specific attributes available in your environment.
