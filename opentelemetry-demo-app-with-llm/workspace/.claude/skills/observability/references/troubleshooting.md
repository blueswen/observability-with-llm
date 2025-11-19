# Troubleshooting Patterns

Investigation patterns and query examples for common observability scenarios.

## Investigation Approach

**Multi-signal correlation**:
1. Metrics → Identify anomaly (what/when/how much)
2. Traces → Map request flow (where/which services)
3. Logs → Extract details (why/error messages)
4. Correlate → Determine root cause

## Error Investigation

### Query Patterns
```promql
# Error rate
(sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))) * 100

# Errors by endpoint
sum by (http_route) (rate(http_requests_total{status=~"5.."}[5m]))

# Error distribution
sum by (status) (rate(http_requests_total{status=~"5.."}[5m]))
```

```traceql
# Error traces
{status=error && service.name="$service"}

# Specific endpoint
{status=error && http.route="$endpoint"}
```

```logql
# Error details
{job="$service"} |= "error" | json | status >= 500

# Top error messages
topk(10, sum by (msg) (count_over_time({job="$service"} |= "error" | json[1h])))
```

## Latency Investigation

### Query Patterns
```promql
# Current percentiles
histogram_quantile(0.95, sum by (le) (rate(http_duration_bucket[5m])))

# Slowest endpoints
topk(10, histogram_quantile(0.95, sum by (http_route, le) (rate(http_duration_bucket[5m]))))

# Latency trend comparison
histogram_quantile(0.95, sum by (le) (rate(http_duration_bucket[5m]))) /
histogram_quantile(0.95, sum by (le) (rate(http_duration_bucket[5m] offset 1h)))
```

```traceql
# Slow traces
{duration > 1s && service.name="$service"}

# Slow dependencies
{db.system != nil && duration > 500ms}
```

```logql
# Slow operations
{job="$service"} | json | unwrap duration_ms | duration_ms > 1000
```

## Service Health

### Query Patterns
```promql
# Service up/down
up{job="$service"}

# Request rate
sum(rate(http_requests_total{service="$service"}[5m]))

# Container restarts
rate(kube_pod_container_status_restarts_total{pod=~"$service.*"}[15m])
```

```traceql
# Recent successful requests
{service.name="$service" && status=ok}

# Dependency failures
{kind="client" && peer.service="$service" && status=error}
```

```logql
# Error logs
{job="$service"} |= "error" | json

# Crash patterns
{job="$service"} |~ "(?i)(panic|crash|fatal|oom)"
```

## Resource Analysis

### Memory
```promql
# Memory usage %
(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100

# Container memory
container_memory_usage_bytes / container_spec_memory_limit_bytes * 100
```

```logql
# OOM patterns
{job="app"} |~ "(?i)(out of memory|oom)"
```

### CPU
```promql
# CPU usage
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# Load average ratio
node_load5 / node_num_cpus
```

### Connections
```promql
# Pool utilization
db_connection_pool_active / db_connection_pool_max * 100
```

```logql
# Connection errors
{job="app"} |~ "(?i)(connection|pool).*(timeout|exhausted|refused)"
```

## Cascading Failures

### Detection Patterns
- Multiple services with simultaneous errors
- Error propagation across service boundaries
- Increasing timeouts across dependencies

### Query Patterns
```traceql
# Identify origin
{status=error} | min(duration) by(service.name)

# Trace propagation
{rootServiceName="frontend" && status=error}

# Failed dependencies
{kind="client" && status=error} by(peer.service)
```

```promql
# Affected services count
count(sum by (service) (rate(http_requests_total{status=~"5.."}[5m])) > 0)
```

## Signal Correlation

### Metrics → Logs → Traces
```
Metrics: Identify high error endpoint
→ Logs: Extract trace_id from error logs
→ Traces: Analyze full request flow
```

### Traces → Logs → Metrics
```
Traces: Find slow trace_id
→ Logs: Get error context for trace
→ Metrics: Verify if pattern or outlier
```

## Common Patterns

| Symptom | Query Starting Points | Correlation |
|---------|----------------------|-------------|
| Error spike | Error rate by endpoint, error traces, error logs | Recent deployments |
| High latency | p95 by endpoint, slow traces, span breakdown | Resource metrics |
| Service down | up metric, recent traces, crash logs | Infrastructure status |
| Resource exhaustion | Memory/CPU/connection metrics, OOM logs | Usage trends |

## Time Comparisons

```promql
# Recent vs historical
metric / (metric offset 1h)    # Hour ago
metric / (metric offset 1d)    # Day ago
metric / (metric offset 7d)    # Week ago
```

Investigate when ratio > 1.5 or < 0.7
