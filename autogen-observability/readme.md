# Autogen Observability

## Quick Start

1. Copy the `.env.template` file to `.env` and fill in your OpenAI API key.

   ```bash
   cp .env.template env
   ```

2. Start the observability backend (e.g., Grafana, Tempo, OpenTelemetry Collector etc.).

   ```bash
    docker-compose up -d
    ```

3. Rerun the multi-agent application.

   ```bash
   # Run the multi-agent application with OpenTelemetry OpenAI Instrumentation
   docker compose up otel-movie-multi-agents
   # Run the multi-agent application with OpenLIT Instrumentation
   docker compose up openlit-movie-multi-agents
   ```

4. Tear down the observability backend after use.

   ```bash
   docker-compose down
   ```

## Reference

1. [OpenLIT Dashboard](https://github.com/openlit/openlit/blob/openlit-1.14.5/docs/latest/connections/prometheus-jaeger.mdx)
2. [OpenLIT Doc - Prometheus + Tempo](https://docs.openlit.io/latest/operator/destinations/prometheus-tempo)
3. [AutoGen Doc - Tracing and Observability](https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/tracing.html)
