# Tempo Traces Guide

Reference for querying traces using TraceQL in the OpenTelemetry Demo application. All traces are collected via OTLP and stored in Tempo.

## Table of Contents

- [TraceQL Basics](#traceql-basics)
- [Resource Attributes](#resource-attributes)
- [Span Attributes](#span-attributes)
- [Event Attributes](#event-attributes)
- [Intrinsic Attributes](#intrinsic-attributes)
- [Common Query Patterns](#common-query-patterns)

## TraceQL Basics

TraceQL queries search for spans matching specific criteria. Basic syntax:

```traceql
{ <selector> }
```

### Scope Prefixes
- `resource.` - Resource-level attributes (service, host, process)
- `span.` - Span-level attributes (HTTP, RPC, database)
- `event:` - Event attributes (exceptions, logs)
- No prefix - Intrinsic attributes (duration, status, name)

### Example Queries
```traceql
# Find traces for checkout service
{ resource.service.name = "checkout" }

# Find slow traces (>1s)
{ duration > 1s }

# Find traces with errors
{ status = error }

# Find HTTP POST requests
{ span.http.method = "POST" }

# Combine conditions
{ resource.service.name = "frontend" && span.http.status_code >= 500 }
```

## Resource Attributes

Resource attributes identify the service, host, and runtime environment.

### Service Identification
```traceql
# By service name
{ resource.service.name = "checkout" }
{ resource.service.name =~ ".*catalog.*" }

# Available services:
# - ad, cart, checkout, currency, email
# - frontend, payment, product-catalog, quote
# - recommendation, shipping, fraud-detection
# - accounting, product-reviews

# By namespace
{ resource.service.namespace = "opentelemetry-demo" }

# By version
{ resource.service.version = "1.10.0" }

# By instance ID
{ resource.service.instance.id = "<instance-id>" }
```

### Host & Container
```traceql
# Host information
{ resource.host.name = "<hostname>" }
{ resource.host.arch = "amd64" }

# Container ID
{ resource.container.id = "<container-id>" }
```

### Operating System
```traceql
{ resource.os.type = "linux" }
{ resource.os.name = "Ubuntu" }
{ resource.os.version = "22.04" }
{ resource.os.description = "Linux 5.15.0" }
```

### Process Information
```traceql
# Process details
{ resource.process.pid = 1 }
{ resource.process.executable.name = "node" }
{ resource.process.executable.path = "/usr/bin/node" }
{ resource.process.command = "node" }
{ resource.process.owner = "appuser" }
```

### Runtime Information
```traceql
# Go runtime
{ resource.process.runtime.name = "go" }
{ resource.process.runtime.version = "go1.22.0" }

# .NET runtime
{ resource.process.runtime.name = "dotnet" }
{ resource.process.runtime.version = "8.0.0" }

# Node.js runtime
{ resource.process.runtime.name = "nodejs" }
{ resource.process.runtime.version = "v20.11.0" }

# Python runtime
{ resource.process.runtime.name = "cpython" }
{ resource.process.runtime.version = "3.12.0" }

# JVM runtime
{ resource.process.runtime.name = "OpenJDK Runtime Environment" }
```

### Telemetry SDK
```traceql
{ resource.telemetry.sdk.name = "opentelemetry" }
{ resource.telemetry.sdk.language = "go" }
{ resource.telemetry.sdk.version = "1.24.0" }

# Auto-instrumentation
{ resource.telemetry.auto.version = "0.48b0" }
{ resource.telemetry.distro.name = "opentelemetry-python" }
```

## Span Attributes

Span attributes describe the operation being performed.

### Application-Specific Attributes

#### Cart Service
```traceql
# Cart operations
{ span.app.cache_hit = true }
{ span.app.cart.items.count > 3 }
```

#### Product Catalog
```traceql
# Product queries
{ span.app.product.id = "OLJCESPC7Z" }
{ span.app.product.name = "Vintage Typewriter" }
{ span.app.products.count > 10 }

# Filtered results
{ span.app.filtered_products.count < 5 }
```

#### Recommendation Service
```traceql
# Recommendations
{ span.app.recommendation.cache_enabled = true }
{ span.app.products_recommended.count >= 4 }
```

#### Ad Service
```traceql
# Ad requests
{ span.app.ads.ad_request_type = "targeted" }
{ span.app.ads.ad_response_type = "banner" }
{ span.app.ads.category = "clothing" }
{ span.app.ads.count > 2 }

# Context keys
{ span.app.ads.contextKeys.count >= 1 }
```

#### Currency Service
```traceql
# Currency conversion
{ span.app.currency.conversion.from = "USD" }
{ span.app.currency.conversion.to = "EUR" }
{ span.app.user.currency = "JPY" }
```

#### Payment Service
```traceql
# Payment processing
{ span.app.payment.amount > 100.0 }
{ span.app.payment.card_type = "visa" }
{ span.app.payment.card_valid = true }
{ span.app.payment.charged = true }
```

#### Shipping Service
```traceql
# Shipping operations
{ span.app.shipping.amount > 5.0 }
{ span.app.shipping.tracking.id != "" }
{ span.app.shipping.cost.total > 10.0 }
```

#### Quote Service
```traceql
# Quote calculations
{ span.app.quote.items.count > 2 }
{ span.app.quote.cost.total > 15.0 }
```

#### Email Service
```traceql
# Email sending
{ span.app.email.recipient =~ ".*@example.com" }
```

#### Order/Checkout
```traceql
# Order processing
{ span.app.order.id != "" }
{ span.app.order.amount > 50.0 }
{ span.app.order.items.count >= 1 }
{ span.app.loyalty.level = "gold" }
```

#### User Context
```traceql
# User information
{ span.app.user.id = "0494c5e0-dde0-48fa-a6d8-f7962f5476bf" }
{ span.app.user.currency = "USD" }
```

### HTTP Attributes

```traceql
# HTTP method
{ span.http.method = "GET" }
{ span.http.method = "POST" }
{ span.http.request.method = "PUT" }

# HTTP status code
{ span.http.status_code >= 500 }
{ span.http.status_code = 200 }
{ span.http.response.status_code >= 400 }

# HTTP route/path
{ span.http.route = "/cart" }
{ span.http.target = "/api/products" }
{ span.url.path = "/checkout" }

# HTTP URL
{ span.http.url =~ ".*checkout.*" }
{ span.url.full =~ ".*product.*" }
{ span.url.scheme = "http" }

# HTTP host
{ span.http.host = "frontend:8080" }
{ span.server.address = "payment" }
{ span.server.port = 8080 }

# Client/peer information
{ span.net.peer.name = "cart" }
{ span.net.peer.port = 8080 }
{ span.network.peer.address = "10.0.0.5" }

# User agent
{ span.http.user_agent =~ ".*Mozilla.*" }
{ span.user_agent.original =~ ".*Chrome.*" }

# Request/response sizes
{ span.http.request_content_length > 1000 }
{ span.http.response_content_length > 5000 }
{ span.http.request.body.size > 100 }
{ span.http.response.body.size > 1000 }
```

### RPC/gRPC Attributes

```traceql
# RPC system
{ span.rpc.system = "grpc" }

# RPC service and method
{ span.rpc.service = "oteldemo.CartService" }
{ span.rpc.method = "AddItem" }
{ span.rpc.service = "oteldemo.ProductCatalogService" && span.rpc.method = "GetProduct" }

# gRPC status
{ span.rpc.grpc.status_code = 0 }    # OK
{ span.rpc.grpc.status_code != 0 }   # Error
{ span.rpc.grpc.status_code = 14 }   # UNAVAILABLE

# Common demo gRPC services:
# - oteldemo.CartService (AddItem, GetCart, EmptyCart)
# - oteldemo.CheckoutService (PlaceOrder)
# - oteldemo.ProductCatalogService (GetProduct, ListProducts, SearchProducts)
# - oteldemo.RecommendationService (ListRecommendations)
# - oteldemo.CurrencyService (Convert, GetSupportedCurrencies)
# - oteldemo.PaymentService (Charge)
# - oteldemo.AdService (GetAds)

# Server information
{ span.server.address = "cart" }
{ span.server.port = 8080 }

# User agent
{ span.rpc.user_agent =~ ".*grpc.*" }
```

### Database Attributes

```traceql
# Redis operations
{ span.db.system = "redis" }
{ span.db.redis.database_index = 0 }
{ span.db.statement =~ ".*GET.*" }
{ span.db.redis.flags = "readonly" }
```

### Feature Flag Attributes

```traceql
# Feature flag evaluations
{ span.feature_flag.key = "productCatalogFailure" }
{ span.feature_flag.provider_name = "flagd" }
{ span.feature_flag.variant = "on" }
{ span.feature_flag.variant = "off" }

# Common feature flags:
# - productCatalogFailure
# - adServiceFailure
# - recommendationCache
# - cartServiceFailure
# - paymentServiceUnreachable
```

### Error Attributes

```traceql
# Error indication
{ span.error = true }
{ span.error.reason != "" }

# gRPC errors
{ span.grpc.error_name = "UNAVAILABLE" }
{ span.grpc.error_message =~ ".*timeout.*" }
```

### Network Attributes

```traceql
# Network protocol
{ span.net.protocol.version = "1.1" }
{ span.network.protocol.version = "2.0" }
{ span.network.type = "ipv4" }
{ span.net.transport = "ip_tcp" }

# Network addresses
{ span.net.sock.peer.addr = "10.0.0.5" }
{ span.net.sock.peer.port = 8080 }
```

### Framework-Specific Attributes

#### Next.js (Frontend)
```traceql
# Next.js routing
{ span.next.route = "/product/[id]" }
{ span.next.span_type = "BaseServer.handleRequest" }
{ span.next.rsc = true }
```

#### Sinatra (Email service)
```traceql
{ span.sinatra.template_name = "email.erb" }
```

#### Envoy (Frontend Proxy)
```traceql
# Envoy proxy
{ span.upstream_cluster = "frontend" }
{ span.downstream_cluster = "external" }
{ span.response_flags = "-" }
{ span.node_id = "frontend-proxy" }
```

### Messaging Attributes

```traceql
# Kafka messages
{ span.messaging.message.body.size > 100 }
```

### Component & Code Location

```traceql
# Component identification
{ span.component = "http" }
{ span.component = "grpc" }

# Code location
{ span.code.function = "GetProduct" }
{ span.code.namespace = "main" }
{ span.code.file.path = "/app/main.go" }
{ span.code.line.number = 42 }

# Thread information
{ span.thread.id = 123 }
{ span.thread.name = "main" }
```

## Event Attributes

Events represent point-in-time occurrences within spans (exceptions, logs, etc.).

### Exception Events

```traceql
# Exception type
{ event:exception.type = "ValueError" }
{ event:exception.type = "NullPointerException" }

# Exception message
{ event:exception.message =~ ".*timeout.*" }
{ event:exception.message =~ ".*connection.*" }

# Exception stacktrace
{ event:exception.stacktrace != "" }

# Exception escaped (uncaught)
{ event:exception.escaped = true }
```

### Feature Flag Events

```traceql
# Feature flag context
{ event:feature_flag.key = "adServiceFailure" }
{ event:feature_flag.provider_name = "flagd" }
{ event:feature_flag.variant = "on" }

# Evaluation details
{ event:feature_flag.result.reason = "TARGETING_MATCH" }
{ event:feature_flag.result.value = "true" }
```

### Payment Events

```traceql
# Transaction tracking
{ event:app.payment.transaction.id != "" }
```

### Shipping Events

```traceql
# Shipping tracking
{ event:app.shipping.tracking.id != "" }
{ event:app.shipping.cost.total > 10.0 }
```

### Messaging Events

```traceql
{ event:message.id != "" }
{ event:message.type = "order_placed" }
{ event:message.uncompressed_size > 500 }
```

## Intrinsic Attributes

Intrinsic attributes are automatically generated for all spans.

### Span Metadata

```traceql
# Span name
{ name = "HTTP GET" }
{ name =~ ".*AddItem.*" }
{ span.name = "oteldemo.CartService/AddItem" }

# Span kind
{ kind = server }
{ kind = client }
{ kind = internal }
{ span.kind = "server" }

# Span status
{ status = ok }
{ status = error }
{ span.status = "UNSET" }

# Status message
{ statusMessage =~ ".*error.*" }
{ span.statusMessage != "" }
```

### Duration

```traceql
# Span duration
{ duration > 1s }
{ duration >= 500ms }
{ span.duration > 100ms }

# Trace duration
{ traceDuration > 2s }
{ trace.duration >= 1s }
```

### Root Span Information

```traceql
# Root span name
{ rootName = "HTTP GET /checkout" }
{ trace.rootName =~ ".*checkout.*" }

# Root service
{ rootServiceName = "frontend" }
{ trace.rootService = "checkout" }
```

### Instrumentation

```traceql
# Instrumentation library
{ instrumentation.name = "go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp" }
{ instrumentation.version = "0.48.0" }
```

## Common Query Patterns

### Service-Specific Traces

```traceql
# All traces for a service
{ resource.service.name = "checkout" }

# Service with errors
{ resource.service.name = "payment" && status = error }

# Service with slow operations
{ resource.service.name = "product-catalog" && duration > 500ms }
```

### HTTP Request Analysis

```traceql
# Slow HTTP requests
{ span.http.method = "GET" && duration > 1s }

# HTTP errors
{ span.http.status_code >= 500 }

# Specific endpoint
{ span.http.route = "/cart" && resource.service.name = "frontend" }

# POST requests to checkout
{ span.http.method = "POST" && span.http.route = "/checkout" }
```

### gRPC Call Analysis

```traceql
# All gRPC calls
{ span.rpc.system = "grpc" }

# Specific service calls
{ span.rpc.service = "oteldemo.CartService" }

# Failed gRPC calls
{ span.rpc.grpc.status_code != 0 }

# Slow gRPC calls
{ span.rpc.system = "grpc" && duration > 200ms }
```

### Error Investigation

```traceql
# All errors
{ status = error }

# Errors in specific service
{ resource.service.name = "payment" && status = error }

# Errors with exceptions
{ status = error && event:exception.type != "" }

# gRPC errors
{ span.rpc.grpc.status_code != 0 }

# HTTP errors
{ span.http.status_code >= 400 }
```

### Feature Flag Impact

```traceql
# Traces affected by feature flags
{ span.feature_flag.key != "" }

# Specific flag enabled
{ span.feature_flag.key = "productCatalogFailure" && span.feature_flag.variant = "on" }

# Flag-induced errors
{ span.feature_flag.variant = "on" && status = error }
```

### Performance Analysis

```traceql
# Very slow traces
{ traceDuration > 5s }

# Slow database operations
{ span.db.system = "redis" && duration > 100ms }

# Slow external calls
{ kind = client && duration > 1s }

# Traces with many spans (>50)
{ } | count() > 50
```

### Business Transaction Tracking

```traceql
# Order placement
{ span.app.order.id != "" }

# High-value orders
{ span.app.order.amount > 100.0 }

# Orders with many items
{ span.app.order.items.count > 5 }

# Payment transactions
{ span.app.payment.transaction.id != "" }

# Specific user activity
{ span.app.user.id = "0494c5e0-dde0-48fa-a6d8-f7962f5476bf" }
```

### Multi-Service Correlation

```traceql
# Frontend to checkout flow
{ rootServiceName = "frontend" } && { resource.service.name = "checkout" }

# Traces spanning multiple services
{ } | count(resource.service.name) > 3

# Payment flow
{ resource.service.name =~ "checkout|payment|currency" }
```

### Aggregations & Metrics

```traceql
# Request rate by service
{ } | rate() by (resource.service.name)

# Error rate
{ status = error } | rate()

# P95 latency by service
{ } | quantile(duration, 0.95) by (resource.service.name)

# Count spans by HTTP status
{ } | count() by (span.http.status_code)
```

### Resource Filtering

```traceql
# Specific runtime
{ resource.process.runtime.name = "go" }

# Specific OS
{ resource.os.type = "linux" }

# SDK version
{ resource.telemetry.sdk.version = "1.24.0" }
```
