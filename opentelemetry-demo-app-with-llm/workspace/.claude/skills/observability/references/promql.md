# PromQL Query Patterns

Prometheus Query Language reference for metrics analysis.

## Metric Types & Selection

### Types
- **Counter**: Monotonic increase (use `rate()` or `increase()`)
- **Gauge**: Current value (use as-is or `avg_over_time()`)
- **Histogram**: Distribution (`histogram_quantile()` for percentiles)
- **Summary**: Pre-calculated quantiles (query `_quantile` metrics directly)

### Label Selection
```promql
# Exact match
{job="api", status="200"}

# Regex
{job=~"api|web", status!~"404|503"}

# Multiple conditions
{namespace="prod", pod=~"api-.*", container!="istio-proxy"}
```

## Core Query Patterns

### Rate & Increase
```promql
# Per-second rate (5min window)
rate(http_requests_total[5m])

# Instant rate (last 2 points - volatile)
irate(cpu_usage[5m])

# Total increase
increase(errors_total[1h])
```

### Aggregation
```promql
# Sum by label (keeps label)
sum by (endpoint) (rate(requests[5m]))

# Sum without label (removes label)
sum without (instance) (rate(requests[5m]))

# Other aggregations
avg(latency_seconds)
max(memory_bytes)
min(disk_free_bytes)
count(up == 1)  # Number of healthy instances
```


### Percentiles & Histograms
```promql
# p95 latency
histogram_quantile(0.95,
  sum by (le) (rate(http_duration_bucket[5m]))
)

# Multiple percentiles
histogram_quantile(0.50, ...)  # Median
histogram_quantile(0.95, ...)  # p95
histogram_quantile(0.99, ...)  # p99

# Average from histogram
sum(rate(http_duration_sum[5m])) / sum(rate(http_duration_count[5m]))
```


## Common Patterns

### RED Method (Request-based)
```promql
# Rate
sum(rate(http_requests_total[5m])) by (service)

# Errors (percentage)
(
  sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)
  /
  sum(rate(http_requests_total[5m])) by (service)
) * 100

# Duration (p95)
histogram_quantile(0.95,
  sum by (service, le) (rate(http_duration_bucket[5m]))
)
```

### USE Method (Resource-based)
```promql
# Utilization: CPU %
100 - (avg(rate(cpu_seconds{mode="idle"}[5m])) * 100)

# Utilization: Memory %
(mem_total - mem_available) / mem_total * 100

# Saturation: Load average
load5 / num_cpus

# Errors: Network errors
rate(network_errors_total[5m])
```

### Time Comparisons
```promql
# Current vs 1 hour ago
metric / (metric offset 1h)

# Week-over-week
metric / (metric offset 7d)

# Day-over-day
metric / (metric offset 1d)
```


## Mathematical Operations

```promql
# Percentage
(partial / total) * 100

# Ratio
metric_a / metric_b

# Absolute value
abs(delta(temp[5m]))

# Rounding
round(avg(latency), 0.01)  # Round to 0.01

# Clamping
clamp(error_rate, 0, 100)  # Limit to 0-100 range
```

## Aggregation Over Time

```promql
# Average over time window
avg_over_time(cpu_usage[5m])

# Max/Min in window
max_over_time(memory[1h])
min_over_time(disk_free[6h])

# Standard deviation
stddev_over_time(latency[5m])

# Count of samples
count_over_time(up[1h])

# Changes (how many times value changed)
changes(up[1h])
```

## Advanced Patterns

### Anomaly Detection
```promql
# Deviation from moving average (z-score)
(
  metric
  -
  avg_over_time(metric[1h])
) / stddev_over_time(metric[1h])

# Spike detection (>2 std dev)
abs(metric - avg_over_time(metric[1h])) > 2 * stddev_over_time(metric[1h])
```


### Label Manipulation
```promql
# Replace label value
label_replace(metric, "new", "$1", "old", "(.*):.*")

# Join labels
label_join(metric, "full", "-", "part1", "part2")
```

### Vector Matching
```promql
# One-to-one
metric_a * metric_b

# Many-to-one (add metadata)
rate(requests[5m])
* on(instance) group_left(version)
version_info
```

## Query Optimization

### Efficient Queries
```promql
# ✅ Good: Filter early
sum(rate(requests{status="500", service="api"}[5m]))

# ❌ Bad: Filter late
sum(rate(requests[5m])) and status="500"

# ✅ Good: Single aggregation
sum by (endpoint) (rate(requests[5m]))

# ❌ Bad: Double aggregation
sum(sum by (instance) (rate(requests[5m])))

# ✅ Good: Appropriate time range
rate(requests[5m])

# ❌ Bad: Too granular (noisy)
rate(requests[10s])
```

### Cardinality Management
```promql
# ❌ Bad: High cardinality labels
sum by (user_id) (requests)  # Millions of users

# ✅ Good: Low cardinality aggregation
sum(requests)  # Single value
sum by (endpoint) (requests)  # ~100 endpoints
```


## Troubleshooting Queries

### High Error Rate
```promql
# Overall error percentage
(sum(rate(requests{status=~"5.."}[5m])) / sum(rate(requests[5m]))) * 100

# Errors by endpoint
sum by (endpoint) (rate(requests{status=~"5.."}[5m]))

# Error trend
rate(requests{status=~"5.."}[5m])
```

### High Latency
```promql
# Current p95/p99
histogram_quantile(0.95, sum by (le) (rate(duration_bucket[5m])))
histogram_quantile(0.99, sum by (le) (rate(duration_bucket[5m])))

# Slowest endpoints
topk(10,
  histogram_quantile(0.95, sum by (endpoint, le) (rate(duration_bucket[5m])))
)

# Latency change
histogram_quantile(0.95, sum by (le) (rate(duration_bucket[5m])))
/
histogram_quantile(0.95, sum by (le) (rate(duration_bucket[5m] offset 1h)))
```

### Resource Issues
```promql
# Memory pressure
(mem_total - mem_available) / mem_total > 0.9

# CPU saturation
100 - (avg(rate(cpu_seconds{mode="idle"}[5m])) * 100) > 90

# Disk space low
(disk_free / disk_total) < 0.1
```

### Service Health
```promql
# Down instances
count(up == 0) by (job)

# Unhealthy ratio
count(up == 0) / count(up) by (job)

# Missing metrics (no data)
absent(metric_name{labels})
absent_over_time(metric_name{labels}[5m])
```

## Quick Reference

| Pattern | Purpose | Example |
|---------|---------|---------|
| `rate()` | Per-second average | `rate(requests[5m])` |
| `increase()` | Total change | `increase(errors[1h])` |
| `histogram_quantile()` | Percentile | `histogram_quantile(0.95, ...)` |
| `sum by` | Aggregate by label | `sum by (service) (...)` |
| `topk()` | Top N | `topk(5, errors)` |
| `offset` | Time shift | `metric offset 1h` |
| `avg_over_time()` | Moving average | `avg_over_time(cpu[5m])` |
| `absent()` | Missing metric | `absent(up{job="api"})` |

## Functions Summary

**Aggregation**: `sum`, `avg`, `min`, `max`, `count`, `topk`, `bottomk`, `quantile`
**Rate**: `rate`, `irate`, `increase`, `delta`, `deriv`
**Time**: `avg_over_time`, `max_over_time`, `min_over_time`, `stddev_over_time`
**Prediction**: `predict_linear`, `holt_winters`
**Math**: `abs`, `ceil`, `floor`, `round`, `clamp`, `sqrt`, `exp`, `ln`, `log2`, `log10`
**Sorting**: `sort`, `sort_desc`
**Label**: `label_replace`, `label_join`

Use PromQL documentation for detailed function syntax when needed.
