# Prometheus Metrics Guide

Reference for querying metrics in the OpenTelemetry Demo application. All metrics are collected via OTLP and scraped by Prometheus.

## Table of Contents

- [Key Services](#key-services)
- [Application Metrics](#application-metrics)
- [HTTP Metrics](#http-metrics)
- [RPC/gRPC Metrics](#rpcgrpc-metrics)
- [Runtime Metrics](#runtime-metrics)
- [Container Metrics](#container-metrics)
- [Feature Flag Metrics](#feature-flag-metrics)
- [OTEL Collector Metrics](#otel-collector-metrics)
- [Common Label Patterns](#common-label-patterns)

## Key Services

Available `service_name` values:
- `ad` - Advertisement service (Java)
- `cart` - Shopping cart service (.NET)
- `checkout` - Checkout service (Go)
- `currency` - Currency conversion service (C++)
- `email` - Email notification service (Ruby)
- `flagd` - Feature flag daemon
- `frontend` - Web frontend (TypeScript)
- `frontend-proxy` - Envoy proxy
- `image-provider` - Static image server (nginx)
- `load-generator` - Traffic generator (Python)
- `otelcol-contrib` - OpenTelemetry Collector
- `payment` - Payment processing service (JavaScript)
- `product-catalog` - Product catalog service (Go)
- `quote` - Shipping quote service (PHP)
- `recommendation` - Product recommendation service (Python)
- `shipping` - Shipping service (Rust)

## Application Metrics

### Ad Service
```promql
# Total ad requests
app_ads_ad_requests_total{service_name="ad"}

# Ad requests by type
app_ads_ad_requests_total{app_ads_ad_request_type="targeted"}
app_ads_ad_requests_total{app_ads_ad_request_type="contextual"}

# Ad responses by type
app_ads_ad_requests_total{app_ads_ad_response_type="banner"}
app_ads_ad_requests_total{app_ads_ad_response_type="video"}
```

### Cart Service (.NET)
```promql
# Add item latency histogram
app_cart_add_item_latency_seconds_bucket{service_name="cart"}
app_cart_add_item_latency_seconds_count{service_name="cart"}
app_cart_add_item_latency_seconds_sum{service_name="cart"}

# Get cart latency histogram
app_cart_get_cart_latency_seconds_bucket{service_name="cart"}
app_cart_get_cart_latency_seconds_count{service_name="cart"}
app_cart_get_cart_latency_seconds_sum{service_name="cart"}

# Average add item latency (seconds)
rate(app_cart_add_item_latency_seconds_sum[5m]) / rate(app_cart_add_item_latency_seconds_count[5m])
```

### Currency Service
```promql
# Currency conversion requests
app_currency_counter_total{service_name="currency"}

# By currency code
app_currency_counter_total{currency_code="USD"}
app_currency_counter_total{currency_code="EUR"}
```

### Frontend Service
```promql
# Total frontend requests
app_frontend_requests_total{service_name="frontend"}

# By HTTP method and route
app_frontend_requests_total{http_method="GET",http_route="/cart"}
app_frontend_requests_total{http_method="POST",http_route="/checkout"}
```

### Payment Service
```promql
# Payment transactions
app_payment_transactions_total{service_name="payment"}

# By currency
app_payment_transactions_total{app_payment_currency="USD"}
app_payment_transactions_total{app_payment_currency="EUR"}
```

### Recommendation Service
```promql
# Recommendation requests
app_recommendations_counter_total{service_name="recommendation"}

# By recommendation type
app_recommendations_counter_total{recommendation_type="similar"}
app_recommendations_counter_total{recommendation_type="popular"}
```

### Shipping Service (Rust)
```promql
# Quote requests
quotes_total{service_name="quote"}
```

## HTTP Metrics

### Server-side HTTP
```promql
# Request duration histogram
http_server_duration_milliseconds_bucket{service_name="frontend"}
http_server_duration_seconds_bucket{service_name="checkout"}

# Request count and latency
http_server_duration_milliseconds_count{service_name="frontend",http_route="/product"}
http_server_duration_milliseconds_sum{service_name="frontend",http_route="/product"}

# Active requests
http_server_active_requests{service_name="frontend"}

# Request/response body sizes
http_server_request_body_size_bytes_bucket
http_server_response_body_size_bytes_bucket

# P95 latency by route
histogram_quantile(0.95,
  rate(http_server_duration_milliseconds_bucket{service_name="frontend"}[5m])
)

# Error rate by status code
rate(http_server_duration_milliseconds_count{http_status_code=~"5.."}[5m])
```

### Client-side HTTP
```promql
# HTTP client duration
http_client_duration_milliseconds_bucket
http_client_request_duration_seconds_bucket

# Request/response sizes
http_client_request_body_size_bytes_bucket
http_client_request_body_size_bytes_sum
```

### Common HTTP Labels
- `service_name` - Originating service
- `http_method` - GET, POST, etc.
- `http_route` - URL route pattern
- `http_status_code` - Response status (200, 404, 500, etc.)
- `http_status_class` - Status class (2xx, 4xx, 5xx)
- `http_scheme` - http or https
- `http_flavor` - HTTP version (1.1, 2.0)
- `server_address` - Target server
- `server_port` - Target port
- `network_protocol_version` - Protocol version

## RPC/gRPC Metrics

### Server-side RPC
```promql
# gRPC request duration
rpc_server_duration_milliseconds_bucket{service_name="cart"}

# By service and method
rpc_server_duration_milliseconds_count{
  rpc_service="oteldemo.CartService",
  rpc_method="AddItem"
}

# gRPC status codes
rpc_server_duration_milliseconds_count{rpc_grpc_status_code="0"}  # OK
rpc_server_duration_milliseconds_count{rpc_grpc_status_code="14"} # UNAVAILABLE

# Request/response sizes
rpc_server_request_size_bytes_bucket
rpc_server_response_size_bytes_bucket
```

### Client-side RPC
```promql
# gRPC client duration
rpc_client_duration_milliseconds_bucket{service_name="checkout"}

# By target service
rpc_client_duration_milliseconds_count{
  rpc_service="oteldemo.PaymentService",
  rpc_method="Charge"
}

# Request/response sizes
rpc_client_request_size_bytes_bucket
rpc_client_response_size_bytes_bucket
```

### Common RPC Labels
- `rpc_system` - grpc
- `rpc_service` - Full service name (e.g., oteldemo.CartService)
- `rpc_method` - Method name (e.g., AddItem, GetCart)
- `rpc_grpc_status_code` - gRPC status (0=OK, 14=UNAVAILABLE, etc.)
- `server_address` - Target server
- `server_port` - Target port

### Common gRPC Routes in Demo
- `/oteldemo.CartService/AddItem`
- `/oteldemo.CartService/GetCart`
- `/oteldemo.CartService/EmptyCart`
- `/get-quote`
- `/ship-order`

## Runtime Metrics

### Go Runtime (checkout, product-catalog, currency, shipping)
```promql
# Goroutines
go_goroutine_count{service_name="checkout"}

# Memory
go_memory_used_bytes{service_name="checkout"}
go_memory_allocated_bytes_total{service_name="checkout"}
go_memory_gc_goal_bytes{service_name="checkout"}

# GC config
go_config_gogc_percent{service_name="checkout"}

# CPU limit
go_processor_limit{service_name="checkout"}
```

### .NET Runtime (cart, accounting)
```promql
# Assemblies
process_runtime_dotnet_assemblies_count{service_name="cart"}

# GC metrics
process_runtime_dotnet_gc_collections_count_total{service_name="cart"}
process_runtime_dotnet_gc_heap_size_bytes{service_name="cart"}
process_runtime_dotnet_gc_committed_memory_size_bytes{service_name="cart"}

# Thread pool
process_runtime_dotnet_thread_pool_threads_count{service_name="cart"}
process_runtime_dotnet_thread_pool_queue_length{service_name="cart"}

# JIT compilation
process_runtime_dotnet_jit_compilation_time_nanoseconds_total{service_name="cart"}
```

### JVM Runtime (ad, fraud-detection)
```promql
# Thread count
jvm_thread_count{service_name="ad"}

# Memory
jvm_memory_used_bytes{service_name="ad",jvm_memory_type="heap"}
jvm_memory_committed_bytes{service_name="ad"}
jvm_memory_limit_bytes{service_name="ad"}

# GC
jvm_gc_duration_seconds_bucket{service_name="ad"}
jvm_gc_duration_seconds_count{service_name="ad",jvm_gc_name="G1 Young Generation"}

# CPU
jvm_cpu_recent_utilization_ratio{service_name="ad"}
jvm_cpu_time_seconds_total{service_name="ad"}
```

### Node.js Runtime (payment)
```promql
# Event loop metrics
nodejs_eventloop_delay_mean_seconds{service_name="payment"}
nodejs_eventloop_delay_p99_seconds{service_name="payment"}
nodejs_eventloop_utilization_ratio{service_name="payment"}

# V8 heap memory
v8js_memory_heap_used_bytes{service_name="payment"}
v8js_memory_heap_limit_bytes{service_name="payment"}

# V8 GC
v8js_gc_duration_seconds_bucket{service_name="payment"}
```

### Python Runtime (recommendation, load-generator)
```promql
# Thread count
process_runtime_cpython_thread_count{service_name="recommendation"}

# Memory
process_runtime_cpython_memory_bytes{service_name="recommendation"}

# GC
process_runtime_cpython_gc_count_bytes_total{service_name="recommendation"}

# CPU
process_runtime_cpython_cpu_utilization_ratio{service_name="recommendation"}
```

## Container Metrics

```promql
# CPU usage
container_cpu_usage_nanoseconds_total{container_name="frontend"}
container_cpu_utilization_ratio{container_name="frontend"}

# Memory usage
container_memory_usage_total_bytes{container_name="frontend"}
container_memory_usage_limit_bytes{container_name="frontend"}
container_memory_percent_ratio{container_name="frontend"}

# Network I/O
container_network_io_usage_rx_bytes_total{container_name="frontend"}
container_network_io_usage_tx_bytes_total{container_name="frontend"}

# Block I/O
container_blockio_io_service_bytes_recursive_total{container_name="frontend"}
```

## Feature Flag Metrics

```promql
# Active feature flag evaluations
feature_flag_evaluation_active_count{service_name="flagd"}

# Evaluation requests
feature_flag_evaluation_requests_total{
  feature_flag_key="productCatalogFailure",
  feature_flag_provider_name="flagd"
}

# Evaluation success
feature_flag_evaluation_success_total{service_name="flagd"}

# By evaluation reason
feature_flag_flagd_evaluation_reason_total{
  feature_flag_key="adServiceFailure",
  feature_flag_reason="STATIC"
}

# Impressions
feature_flag_flagd_impression_total{
  feature_flag_key="recommendationCache",
  feature_flag_variant="on"
}
```

### Common Feature Flags in Demo
- `productCatalogFailure` - Simulates product catalog failures
- `adServiceFailure` - Simulates ad service failures
- `recommendationCache` - Controls recommendation caching
- `cartServiceFailure` - Simulates cart service failures
- `paymentServiceUnreachable` - Simulates payment unavailability

## OTEL Collector Metrics

### Receiver Metrics
```promql
# Spans accepted
otelcol_receiver_accepted_spans_total{receiver="otlp"}

# Metrics accepted
otelcol_receiver_accepted_metric_points_total{receiver="otlp"}

# Logs accepted
otelcol_receiver_accepted_log_records_total{receiver="otlp"}

# Refused data
otelcol_receiver_refused_spans_total{receiver="otlp"}
```

### Processor Metrics
```promql
# Batch processor
otelcol_processor_batch_batch_send_size_bucket
otelcol_processor_batch_timeout_trigger_send_total

# Accepted/outgoing
otelcol_processor_accepted_spans_total{processor="batch"}
otelcol_processor_outgoing_items_total{processor="batch"}
```

### Exporter Metrics
```promql
# Sent spans
otelcol_exporter_sent_spans_total{exporter="otlp/jaeger"}
otelcol_exporter_sent_spans_total{exporter="otlp/tempo"}

# Sent metrics
otelcol_exporter_sent_metric_points_total{exporter="prometheus"}

# Failed exports
otelcol_exporter_send_failed_spans_total{exporter="otlp/jaeger"}

# Queue metrics
otelcol_exporter_queue_size{exporter="otlp/jaeger"}
otelcol_exporter_queue_capacity{exporter="otlp/jaeger"}
```

### Collector Process Metrics
```promql
# CPU
otelcol_process_cpu_seconds_total

# Memory
otelcol_process_memory_rss_bytes
otelcol_process_runtime_heap_alloc_bytes

# Uptime
otelcol_process_uptime_seconds_total
```

## Common Label Patterns

### Service Identification
```promql
{service_name="checkout"}
{service_name="frontend",service_namespace="opentelemetry-demo"}
{service_instance_id="<instance-id>"}
```

### HTTP Filtering
```promql
# By status
{http_status_code="200"}
{http_status_code=~"5.."}  # 5xx errors
{http_status_class="2xx"}

# By route
{http_route="/cart"}
{http_route=~"/api/.*"}

# By method
{http_method="POST"}
{http_method=~"GET|POST"}
```

### RPC/gRPC Filtering
```promql
# By service and method
{rpc_service="oteldemo.CartService",rpc_method="AddItem"}

# By status
{rpc_grpc_status_code="0"}   # OK
{rpc_grpc_status_code!="0"}  # Errors
```

### Container Filtering
```promql
{container_name="frontend"}
{container_id="<id>"}
```

### Feature Flag Filtering
```promql
{feature_flag_key="productCatalogFailure"}
{feature_flag_variant="on"}
{feature_flag_provider_name="flagd"}
{feature_flag_reason="TARGETING_MATCH"}
```

## Common Query Patterns

### Request Rate
```promql
# Total request rate
rate(http_server_duration_milliseconds_count{service_name="frontend"}[5m])

# By route
sum by (http_route) (
  rate(http_server_duration_milliseconds_count{service_name="frontend"}[5m])
)
```

### Error Rate
```promql
# HTTP errors
rate(http_server_duration_milliseconds_count{http_status_code=~"5.."}[5m])

# Error percentage
sum(rate(http_server_duration_milliseconds_count{http_status_code=~"5.."}[5m]))
/
sum(rate(http_server_duration_milliseconds_count[5m]))
* 100
```

### Latency Percentiles
```promql
# P50, P95, P99
histogram_quantile(0.50, rate(http_server_duration_milliseconds_bucket[5m]))
histogram_quantile(0.95, rate(http_server_duration_milliseconds_bucket[5m]))
histogram_quantile(0.99, rate(http_server_duration_milliseconds_bucket[5m]))
```

### Resource Utilization
```promql
# CPU
rate(container_cpu_usage_nanoseconds_total{container_name="frontend"}[5m])

# Memory percentage
container_memory_percent_ratio{container_name="frontend"} * 100
```

### Top-N Services
```promql
# Top 5 services by request count
topk(5,
  sum by (service_name) (
    rate(http_server_duration_milliseconds_count[5m])
  )
)

# Top 5 slowest endpoints
topk(5,
  histogram_quantile(0.95,
    rate(http_server_duration_milliseconds_bucket[5m])
  ) by (http_route)
)
```
