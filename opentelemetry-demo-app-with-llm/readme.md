# OpenTelemetry Demo App with LLM

This example demonstrates using LLM for debugging with Grafana MCP, Tempo MCP, and Claude Skills. The example application is based on the [OpenTelemetry Demo](https://opentelemetry.io/docs/demo/).

## Overview

This setup allows you to:

- Analyze metrics, logs, and traces using MCP servers
- Debug service issues with AI-powered analysis
- Simulate failures to test debugging workflows

## Quick Start

### 1. Start the Observability Backend

Launch Grafana, Tempo, OpenTelemetry Collector, and other backend services:

```bash
docker compose up -d
```

### 2. Access Services

Once the services are running, you can access:

- **Grafana**: <http://localhost:8080/grafana/>
  - Login credentials: `admin` / `admin`
- **OpenTelemetry Demo UI**: <http://localhost:8080>
- **Feature Flags**: <http://localhost:8080/feature>
  - Enable the `paymentFailure` flag to simulate payment service failures
- **Jaeger UI**: <http://localhost:8080/jaeger/ui>
- **Load Generator**: <http://localhost:8080/loadgen/>

### 3. Create Grafana API Key

To enable MCP integration with Grafana:

1. Go to Grafana Service Accounts <http://localhost:8080/grafana/org/serviceaccounts>
2. Click **Add service account**
3. Configure the service account:
   - **Name**: `mcp`
   - **Role**: `Admin`
4. Click **Add service account token**
   - **Name**: `mcp`
   - **Expiration**: `No Expiration`
5. Copy the generated Token as API key for later use.

### 4. Configure MCP Settings

Copy the MCP configuration template and add your Grafana API key:

```bash
cp workspace/.mcp.json.teamplate workspace/.mcp.json
```

Edit `workspace/.mcp.json` and fill in your Grafana API key.

### 5. Debug with Claude

Open Claude Code in the `workspace/` directory and choose one of the following approaches:

#### Option A: With Claude Skills

Use this prompt to leverage Claude's skills along with MCP servers:

```text
Use your skills and Grafana MCP (Metrics, Logs) and Tempo MCP (Traces) to find the issue in the otel-demo-architecture service.
```

For more detailed analysis:

```text
Provide details about Critical Issue: Payment Service Failures, including the specific failed endpoint and the error rate with related metrics.
```

#### Option B: Without Skills (MCP Only)

Use only MCP servers for debugging:

```text
Only use Grafana MCP (Metrics, Logs) and Tempo MCP (Traces) to find the issue in my service.
```

### 6. Clean Up

Stop and remove all containers when you're done:

```bash
docker compose down -v
```

## Reference

1. [OpenTelemetry Demo](https://opentelemetry.io/docs/demo/)
