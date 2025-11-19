# LogQL Query Patterns

Loki Query Language reference for log analysis.

## Query Structure

LogQL queries have two types:
- **Log queries**: Return log lines → `{labels} | filters | parsers`
- **Metric queries**: Return numbers → `aggregation(log_query)`

## Stream Selection

```logql
# Exact label match
{job="api", level="error"}

# Regex match
{job=~"api|web", level!="debug"}

# Multiple labels
{namespace="prod", pod=~"checkout-.*", level=~"error|fatal"}
```

**Optimization**: Use specific labels to reduce data scanned.

## Line Filtering

### Text Filters
```logql
# Contains (case-sensitive)
{job="api"} |= "error"

# Not contains
{job="api"} != "health check"

# Regex match
{job="api"} |~ "error|exception|failed"

# Regex not match
{job="api"} !~ "debug|trace|info"

# Case-insensitive regex
{job="api"} |~ "(?i)error"
```

### Chaining Filters
```logql
# AND logic (all must match)
{job="api"} |= "error" |= "database"

# Combine include/exclude
{job="api"} |= "error" != "timeout" !~ "retry"
```

**Performance Tip**: Filter early with `|=` before parsing.

## Parsing

### JSON
```logql
# Parse all JSON fields
{job="api"} | json

# Extract specific fields
{job="api"} | json status, method, path, duration_ms

# Filter after parsing
{job="api"} | json | status >= 500

# Nested fields
{job="api"} | json | line_format "{{.user.email}}"
```

### Logfmt
```logql
# Parse logfmt
{job="api"} | logfmt

# Extract fields
{job="api"} | logfmt level, msg, duration

# Filter
{job="api"} | logfmt | level="error" | duration > 1000
```

### Pattern
```logql
# Extract with pattern
{job="api"} | pattern `<ip> <user> [<timestamp>] "<method> <path>" <status> <size>`

# Use extracted fields
{job="api"} | pattern `<_> <status> <_>` | status >= 500
```

### Regexp
```logql
# Named capture groups
{job="api"} | regexp `status=(?P<status>\d+) duration=(?P<duration>\d+)ms`

# Filter extracted
{job="api"} | regexp `status=(?P<code>\d+)` | code >= 500
```

**Best Practice**: Use JSON/logfmt when possible (faster than regexp).

## Line Formatting

```logql
# Format output
{job="api"} | json | line_format "{{.method}} {{.path}} - {{.status}}"

# Conditional formatting
{job="api"} | json | line_format "{{if eq .status \"500\"}}ERROR{{else}}OK{{end}}"

# Include timestamp
{job="api"} | json | line_format "{{.timestamp}} [{{.level}}] {{.msg}}"
```

## Metric Queries

### Rate & Count
```logql
# Log lines per second
rate({job="api"}[5m])

# Error rate
rate({job="api"} |= "error"[5m])

# Total count
count_over_time({job="api"}[5m])

# Error count
count_over_time({job="api"} |= "error"[1h])
```

### Aggregation
```logql
# Sum across all streams
sum(rate({job="api"}[5m]))

# Sum by label
sum by (level) (rate({job=~"api|web"}[5m]))

# Average
avg(count_over_time({job="api"}[5m]))

# Top N
topk(5, sum by (endpoint) (rate({job="api"} | json[5m])))
```

### Unwrap (Extract Values)
```logql
# Average duration
avg_over_time({job="api"} | json | unwrap duration_ms[5m])

# p95 duration
quantile_over_time(0.95, {job="api"} | json | unwrap duration_ms[5m])

# Sum bytes
sum_over_time({job="api"} | json | unwrap bytes_sent[5m])

# Max/Min
max_over_time({job="api"} | json | unwrap latency[5m])
min_over_time({job="api"} | json | unwrap latency[5m])
```

**Handle Parse Errors**: Add `| __error__=""` after unwrap if needed.

## Common Patterns

### Error Analysis
```logql
# Error count by type
sum by (error_type) (
  count_over_time({job="api"} |= "error" | json[5m])
)

# Top error messages
topk(10,
  sum by (msg) (
    count_over_time({job="api"} |= "error" | json[1h])
  )
)

# Error percentage
(
  sum(rate({job="api"} |= "error"[5m]))
  /
  sum(rate({job="api"}[5m]))
) * 100
```

### Performance Analysis
```logql
# Average response time
avg_over_time({job="api"} | json | unwrap duration_ms[5m])

# P95/P99 latency
quantile_over_time(0.95, {job="api"} | json | unwrap duration_ms[5m])
quantile_over_time(0.99, {job="api"} | json | unwrap duration_ms[5m])

# Slow requests (log query)
{job="api"} | json | duration_ms > 1000

# Slowest endpoints (metric query)
topk(10,
  avg_over_time({job="api"} | json | unwrap duration_ms[5m]) by (endpoint)
)
```

### Traffic Analysis
```logql
# Request rate
sum(rate({job="api"}[5m]))

# Requests by endpoint
sum by (endpoint) (rate({job="api"} | json[5m]))

# Requests by method
sum by (method) (rate({job="api"} | json[5m]))

# Top endpoints
topk(10, sum by (path) (rate({job="api"} | json[5m])))
```

## Pipeline Optimization

```logql
# ✅ Good: Filter then parse
{job="api"} |= "500" | json | status >= 500

# ❌ Bad: Parse everything
{job="api"} | json | status >= 500

# ✅ Good: Specific labels
{job="api", namespace="prod"} |= "error"

# ❌ Bad: Too broad
{} |= "error"  # Scans all logs

# ✅ Good: Reasonable time range
count_over_time({job="api"}[5m])

# ❌ Bad: Too wide
count_over_time({job="api"}[24h])  # Slow
```


## Correlation with Traces

```logql
# Find logs for specific trace
{job="api"} | json | trace_id="abc123def456"

# Get trace ID from error logs
{job="api"} |= "error" | json | line_format "trace_id={{.trace_id}}"
```

Use trace_id to link logs → traces in Tempo.

## Troubleshooting Queries

### Find Errors
```logql
# All errors
{job="api"} |= "error"

# Specific error types
{job="api"} |~ "(?i)(exception|error|failed)"

# Errors with stack traces
{job="api"} |~ "Exception|Traceback"

# 5xx errors
{job="api"} | json | status >= 500
```

### Debug Slow Requests
```logql
# Requests over 1 second
{job="api"} | json | duration_ms > 1000

# Slowest requests
{job="api"} | json | line_format "{{.duration_ms}}ms {{.method}} {{.path}}" | duration_ms > 1000
```

### Security Investigation
```logql
# Failed auth attempts
{job="auth"} |= "failed" | json | status="401"

# Brute force detection (metric query)
sum by (ip) (
  count_over_time({job="auth"} |= "failed"[1m])
) > 10

# Unauthorized access
{job="api"} | json | status=~"401|403"
```

## Label Operations

```logql
# Add label from field
{job="api"} | json | label_format status_code="{{.status}}"

# Create severity label
{job="api"} | json | label_format severity="{{if ge .status 500}}critical{{else}}normal{{end}}"

# Rename label
{job="api"} | label_format service="{{.job}}"
```

Use for grouping in metric queries.

## Quick Reference

| Operator | Purpose | Example |
|----------|---------|---------|
| `\|=` | Contains | `{job="api"} \|= "error"` |
| `!=` | Not contains | `{job="api"} != "debug"` |
| `\|~` | Regex | `{job="api"} \|~ "error\|fail"` |
| `!~` | Not regex | `{job="api"} !~ "health"` |
| `\| json` | Parse JSON | `{job="api"} \| json` |
| `\| logfmt` | Parse logfmt | `{job="api"} \| logfmt` |
| `\| pattern` | Pattern extract | `{job="api"} \| pattern \`<ip> <msg>\`` |
| `\| line_format` | Format output | `{job="api"} \| json \| line_format "{{.msg}}"` |
| `\| unwrap` | Extract number | `{job="api"} \| json \| unwrap duration` |
| `rate()` | Per-second rate | `rate({job="api"}[5m])` |
| `count_over_time()` | Total count | `count_over_time({job="api"}[5m])` |
| `avg_over_time()` | Average value | `avg_over_time({job="api"} \| json \| unwrap duration[5m])` |
| `quantile_over_time()` | Percentile | `quantile_over_time(0.95, {job="api"} \| unwrap duration[5m])` |

## Functions

**Aggregation**: `sum`, `avg`, `min`, `max`, `count`, `topk`, `bottomk`
**Range**: `rate`, `count_over_time`, `avg_over_time`, `max_over_time`, `min_over_time`, `quantile_over_time`, `stddev_over_time`, `sum_over_time`
**Parsing**: `json`, `logfmt`, `pattern`, `regexp`
**Formatting**: `line_format`, `label_format`
**Filtering**: `|=`, `!=`, `|~`, `!~`

Reference Loki docs for detailed syntax.
