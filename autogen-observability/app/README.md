# Autogen Observability Demo Application

## Development

1. Copy the `.env.template` file to `.env` and fill in your OpenAI API key.

   ```bash
   cp .env.template .env
   ```

2. Start the observability backend (e.g., Grafana, Tempo, OpenTelemetry Collector etc.).

   ```bash
   docker-compose up -d
   ```

3. Install the required dependencies.

   ```bash
   uv sync
   ```

4. Run the application.

   ```bash
   # OpenAI Instrumentation
    uv run otel-multi-agent.py
   # OpenLit
   uv run openlit-multi-agent.py
   ```
