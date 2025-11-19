import asyncio
import json
import logging
import os
import re
from typing import Any, Dict

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_core import CancellationToken
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.instrumentation.openai import OpenAIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

load_dotenv()

otel_collector_endpoint = os.getenv("OTEL_COLLECTOR_ENDPOINT")
if not otel_collector_endpoint:
    raise RuntimeError("OTEL_COLLECTOR_ENDPOINT not found in environment or .env")
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY not found in environment or .env")

service_name = os.getenv("SERVICE_NAME", "otel-movie-multi-agents")

LoggingInstrumentor().instrument(set_logging_format=True)
logger = logging.getLogger(__name__)

# Set up telemetry
otel_exporter = OTLPSpanExporter(endpoint=otel_collector_endpoint, insecure=True)
span_processor = BatchSpanProcessor(otel_exporter)
tracer_provider = TracerProvider(resource=Resource({"service.name": service_name}))
tracer_provider.add_span_processor(span_processor)
trace.set_tracer_provider(tracer_provider)
OpenAIInstrumentor().instrument()


# ==================== Mock Tools ====================


def search_streaming_tw_tool(movie_title: str) -> str:
    """Search streaming platforms in Taiwan"""
    if "Harry Potter" in movie_title or "Philosopher's Stone" in movie_title:
        return """Taiwan Streaming Availability:
        - Netflix TW: Available, 4K quality, Subscription: $8.99/month (NT$270)
        - Disney+ TW: Not available
        - HBO GO TW: Available, HD quality, Subscription: $4.99/month (NT$150)
        - friDay Video: Available, Rental: $3.99 (NT$120)
        """
    return "No streaming data found for Taiwan."


def search_streaming_us_tool(movie_title: str) -> str:
    """Search streaming platforms in United States"""
    if "Harry Potter" in movie_title or "Philosopher's Stone" in movie_title:
        return """United States Streaming Availability:
        - Netflix US: Not available
        - Disney+ US: Not available
        - HBO Max US: Available, 4K quality, Subscription: $15.99/month
        - Peacock: Available, HD quality, Subscription: $5.99/month
        """
    return "No streaming data found for United States."


def search_streaming_jp_tool(movie_title: str) -> str:
    """Search streaming platforms in Japan"""
    if "Harry Potter" in movie_title or "Philosopher's Stone" in movie_title:
        return """Japan Streaming Availability:
        - Netflix JP: Not available
        - Amazon Prime Video JP: Available, 4K quality, Subscription: $6.99/month (¥900)
        - U-NEXT: Available, HD quality, Subscription: $18.99/month (¥2,189)
        - Hulu JP: Available, HD quality, Subscription: $9.99/month (¥1,026)
        """
    return "No streaming data found for Japan."


def search_reviews_tool(movie_title: str) -> str:
    """Search movie reviews and ratings"""
    if "Harry Potter" in movie_title or "Philosopher's Stone" in movie_title:
        return """Movie Reviews and Ratings:
        - IMDb: 7.6/10 (787K votes)
        - Rotten Tomatoes: 81% (Fresh) - Critics: 81%, Audience: 82%
        - Metacritic: 65/100 (Critics), 8.2/10 (Users)
        - CinemaScore: A
        """
    return "No review data found."


def search_synopsis_tool(movie_title: str) -> str:
    """Search movie synopsis and information"""
    if "Harry Potter" in movie_title or "Philosopher's Stone" in movie_title:
        return """Movie Information:
        Title: Harry Potter and the Philosopher's Stone (Sorcerer's Stone in US)
        Release Date: November 16, 2001
        Director: Chris Columbus
        Cast: Daniel Radcliffe, Emma Watson, Rupert Grint
        Runtime: 152 minutes
        Genre: Fantasy, Adventure, Family
        
        Synopsis: An orphaned boy discovers he is a wizard and enrolls at Hogwarts School 
        of Witchcraft and Wizardry, where he makes friends, learns magic, and uncovers 
        the truth about his parents' mysterious death.
        """
    return "No synopsis data found."


def search_boxoffice_tool(movie_title: str) -> str:
    """Search movie box office performance"""
    if "Harry Potter" in movie_title or "Philosopher's Stone" in movie_title:
        return """Box Office Performance:
        - Worldwide Gross: $1,024,000,000
        - North America: $318,000,000
        - International: $706,000,000
        - Production Budget: $125,000,000
        - Opening Weekend (US): $90,294,621
        - Release Year: 2001
        
        Achievement: #2 highest-grossing film of 2001, #3 all-time at release
        """
    return "No box office data found."


def compare_subscription_prices_tool(prices: str) -> str:
    """Compare subscription prices and find the cheapest option"""
    price_pattern = r"([A-Za-z\s+]+):\s*\$?([\d.]+)"
    matches = re.findall(price_pattern, prices)

    if not matches:
        return "Unable to parse prices."

    price_list = [(platform.strip(), float(price)) for platform, price in matches]
    price_list.sort(key=lambda x: x[1])

    result = "Price Comparison (sorted by cheapest first):\n"
    for i, (platform, price) in enumerate(price_list, 1):
        result += f"{i}. {platform}: ${price:.2f}/month\n"

    cheapest = price_list[0]
    result += f"\n✅ Cheapest Option: {cheapest[0]} at ${cheapest[1]:.2f}/month"

    return result


# ==================== Agent Executor ====================


class DynamicAgentExecutor:
    """Executes agents based on a structured plan from PlanningAgent"""

    def __init__(self, agents: Dict[str, AssistantAgent], tracer):
        self.agents = agents
        self.tracer = tracer
        self.results = {}

    async def run_agent(self, agent_name: str, task: str) -> str:
        """Run a single agent with tracing"""
        if agent_name not in self.agents:
            return f"Error: Agent {agent_name} not found"

        with self.tracer.start_as_current_span(f"execute_{agent_name}"):
            logger.error(f"  🤖 {agent_name}: {task[:60]}...")

            agent = self.agents[agent_name]
            cancellation_token = CancellationToken()

            response = await agent.on_messages(
                [TextMessage(content=task, source="user")],
                cancellation_token=cancellation_token,
            )

            result = response.chat_message.content
            self.results[agent_name] = result
            logger.error(f"  ✅ {agent_name} completed")
            return result

    async def execute_phase(self, phase: Dict[str, Any]) -> Dict[str, str]:
        """Execute a phase with parallel or sequential execution"""
        phase_name = phase.get("phase_name", "Unknown Phase")
        execution_mode = phase.get("execution_mode", "sequential")
        tasks = phase.get("tasks", [])

        logger.error(f"\n{'=' * 80}")
        logger.error(f"📋 {phase_name} ({execution_mode.upper()})")
        logger.error(f"{'=' * 80}")

        with self.tracer.start_as_current_span(f"phase_{phase_name.replace(' ', '_')}"):
            if execution_mode == "parallel":
                # Execute all tasks in parallel
                coroutines = [
                    self.run_agent(task["agent"], task["task"]) for task in tasks
                ]
                results = await asyncio.gather(*coroutines)
                return {task["agent"]: result for task, result in zip(tasks, results)}

            else:  # sequential
                results = {}
                for task in tasks:
                    result = await self.run_agent(task["agent"], task["task"])
                    results[task["agent"]] = result
                return results

    async def execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the entire plan generated by PlanningAgent"""
        phases = plan.get("phases", [])

        logger.error(f"\n{'=' * 80}")
        logger.error(f"🎯 Executing Plan: {plan.get('plan_name', 'Unknown')}")
        logger.error(f"📝 Description: {plan.get('description', 'N/A')}")
        logger.error(f"{'=' * 80}")

        with self.tracer.start_as_current_span("execute_full_plan"):
            for phase in phases:
                await self.execute_phase(phase)

        return self.results


# ==================== Plan Parser ====================


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """Extract JSON from text that may contain markdown code blocks"""
    # Try to find JSON in code blocks
    json_pattern = r"```json\s*(.*?)\s*```"
    match = re.search(json_pattern, text, re.DOTALL)

    if match:
        json_str = match.group(1)
    else:
        # Try to find raw JSON
        json_str = text

    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON: {e}")
        logger.error(f"Text: {text[:500]}...")
        return None


# ==================== Main Function ====================


async def main() -> None:
    model_client = OpenAIChatCompletionClient(model="gpt-4o")
    tracer = trace.get_tracer(service_name)

    with tracer.start_as_current_span("dynamic_agent_orchestration"):
        logger.error("=" * 80)
        logger.error(
            "Harry Potter Streaming Platform Query - Dynamic Agent Orchestration"
        )
        logger.error("=" * 80)

        # ==================== Initialize Agents ====================

        planning_agent = AssistantAgent(
            "PlanningAgent",
            model_client=model_client,
            system_message="""You are a planning coordinator that creates structured execution plans.

Available Agents:
- StreamingAgent_TW: Searches Taiwan streaming platforms
- StreamingAgent_US: Searches US streaming platforms
- StreamingAgent_JP: Searches Japan streaming platforms
- ReviewAgent: Gets movie reviews and ratings
- SynopsisAgent: Gets movie synopsis and information
- BoxOfficeAgent: Gets box office performance data
- DataAnalystAgent: Analyzes and compares prices

Your job: Analyze the user's request and output a structured JSON execution plan.

JSON Format:
{
  "plan_name": "Brief plan name",
  "description": "What this plan does",
  "phases": [
    {
      "phase_name": "Phase 1: Regional Streaming Search",
      "execution_mode": "parallel",  // or "sequential"
      "tasks": [
        {"agent": "StreamingAgent_TW", "task": "Search Taiwan platforms for Harry Potter"},
        {"agent": "StreamingAgent_US", "task": "Search US platforms for Harry Potter"},
        {"agent": "StreamingAgent_JP", "task": "Search Japan platforms for Harry Potter"}
      ]
    },
    {
      "phase_name": "Phase 2: Movie Information",
      "execution_mode": "parallel",
      "tasks": [
        {"agent": "ReviewAgent", "task": "Get reviews for Harry Potter"},
        {"agent": "SynopsisAgent", "task": "Get synopsis for Harry Potter"},
        {"agent": "BoxOfficeAgent", "task": "Get box office for Harry Potter"}
      ]
    },
    {
      "phase_name": "Phase 3: Price Analysis",
      "execution_mode": "sequential",
      "tasks": [
        {"agent": "DataAnalystAgent", "task": "Compare all subscription prices"}
      ]
    }
  ]
}

Rules:
1. Use "parallel" for tasks that can run simultaneously
2. Use "sequential" for tasks that depend on previous results
3. Regional streaming searches should be parallel
4. Movie information searches should be parallel
5. Price analysis should be sequential (after streaming data)
6. Output ONLY valid JSON, no additional text

Respond with the JSON plan wrapped in ```json ``` code block.
""",
        )

        streaming_agent_tw = AssistantAgent(
            "StreamingAgent_TW",
            model_client=model_client,
            tools=[search_streaming_tw_tool],
            system_message="Search Taiwan streaming platforms. Use search_streaming_tw_tool. Be concise.",
        )

        streaming_agent_us = AssistantAgent(
            "StreamingAgent_US",
            model_client=model_client,
            tools=[search_streaming_us_tool],
            system_message="Search US streaming platforms. Use search_streaming_us_tool. Be concise.",
        )

        streaming_agent_jp = AssistantAgent(
            "StreamingAgent_JP",
            model_client=model_client,
            tools=[search_streaming_jp_tool],
            system_message="Search Japan streaming platforms. Use search_streaming_jp_tool. Be concise.",
        )

        review_agent = AssistantAgent(
            "ReviewAgent",
            model_client=model_client,
            tools=[search_reviews_tool],
            system_message="Search movie reviews. Use search_reviews_tool. Be concise.",
        )

        synopsis_agent = AssistantAgent(
            "SynopsisAgent",
            model_client=model_client,
            tools=[search_synopsis_tool],
            system_message="Search movie synopsis. Use search_synopsis_tool. Be concise.",
        )

        boxoffice_agent = AssistantAgent(
            "BoxOfficeAgent",
            model_client=model_client,
            tools=[search_boxoffice_tool],
            system_message="Search box office data. Use search_boxoffice_tool. Be concise.",
        )

        data_analyst_agent = AssistantAgent(
            "DataAnalystAgent",
            model_client=model_client,
            tools=[compare_subscription_prices_tool],
            system_message="""Analyze subscription prices using compare_subscription_prices_tool.
            Extract all prices from previous results and compare them.
            Format: "Platform1: $X.XX, Platform2: $Y.YY, ..." """,
        )

        # Create agent registry
        agents = {
            "StreamingAgent_TW": streaming_agent_tw,
            "StreamingAgent_US": streaming_agent_us,
            "StreamingAgent_JP": streaming_agent_jp,
            "ReviewAgent": review_agent,
            "SynopsisAgent": synopsis_agent,
            "BoxOfficeAgent": boxoffice_agent,
            "DataAnalystAgent": data_analyst_agent,
        }

        # ==================== Step 1: Planning Phase ====================
        logger.error("\n" + "=" * 80)
        logger.error("🎯 STEP 1: Planning Phase")
        logger.error("=" * 80)

        user_task = """I want to rewatch "Harry Potter and the Philosopher's Stone" on a streaming platform. 
Where can I watch it in Taiwan, US, and Japan? Also provide box office performance, reviews, and find the cheapest subscription option."""

        with tracer.start_as_current_span("planning_phase"):
            logger.error(f"\n📝 User Query: {user_task}\n")
            logger.error("🤔 PlanningAgent is analyzing the request...")

            cancellation_token = CancellationToken()
            response = await planning_agent.on_messages(
                [TextMessage(content=user_task, source="user")],
                cancellation_token=cancellation_token,
            )

            plan_text = response.chat_message.content
            logger.error("\n📋 Plan Generated:")
            logger.error(plan_text)

        # ==================== Step 2: Parse Plan ====================
        logger.error("\n" + "=" * 80)
        logger.error("🔍 STEP 2: Parsing Execution Plan")
        logger.error("=" * 80)

        plan = extract_json_from_text(plan_text)

        if not plan:
            logger.error("❌ Failed to parse plan. Using fallback plan.")
            # Fallback plan
            plan = {
                "plan_name": "Fallback Plan",
                "description": "Manual execution plan",
                "phases": [
                    {
                        "phase_name": "Phase 1: Regional Streaming Search",
                        "execution_mode": "parallel",
                        "tasks": [
                            {
                                "agent": "StreamingAgent_TW",
                                "task": "Search Taiwan platforms for Harry Potter and the Philosopher's Stone",
                            },
                            {
                                "agent": "StreamingAgent_US",
                                "task": "Search US platforms for Harry Potter and the Philosopher's Stone",
                            },
                            {
                                "agent": "StreamingAgent_JP",
                                "task": "Search Japan platforms for Harry Potter and the Philosopher's Stone",
                            },
                        ],
                    },
                    {
                        "phase_name": "Phase 2: Movie Information",
                        "execution_mode": "parallel",
                        "tasks": [
                            {
                                "agent": "ReviewAgent",
                                "task": "Get reviews for Harry Potter and the Philosopher's Stone",
                            },
                            {
                                "agent": "SynopsisAgent",
                                "task": "Get synopsis for Harry Potter and the Philosopher's Stone",
                            },
                            {
                                "agent": "BoxOfficeAgent",
                                "task": "Get box office data for Harry Potter and the Philosopher's Stone",
                            },
                        ],
                    },
                    {
                        "phase_name": "Phase 3: Price Analysis",
                        "execution_mode": "sequential",
                        "tasks": [
                            {
                                "agent": "DataAnalystAgent",
                                "task": "Compare subscription prices: Netflix TW: $8.99, HBO GO TW: $4.99, HBO Max US: $15.99, Peacock US: $5.99, Amazon Prime JP: $6.99, U-NEXT JP: $18.99, Hulu JP: $9.99",
                            }
                        ],
                    },
                ],
            }

        logger.error(f"✅ Plan parsed successfully: {plan.get('plan_name')}")
        logger.error(f"   Phases: {len(plan.get('phases', []))}")

        # ==================== Step 3: Execute Plan ====================
        executor = DynamicAgentExecutor(agents, tracer)
        results = await executor.execute_plan(plan)

        # ==================== Step 4: Generate Summary ====================
        logger.error("\n" + "=" * 80)
        logger.error("📊 FINAL SUMMARY")
        logger.error("=" * 80)

        summary = f"""
{"=" * 80}
Harry Potter and the Philosopher's Stone - Complete Streaming Guide
{"=" * 80}

STREAMING AVAILABILITY:

🇹🇼 Taiwan:
{results.get("StreamingAgent_TW", "N/A")}

🇺🇸 United States:
{results.get("StreamingAgent_US", "N/A")}

🇯🇵 Japan:
{results.get("StreamingAgent_JP", "N/A")}

{"=" * 80}

💰 PRICE ANALYSIS:
{results.get("DataAnalystAgent", "N/A")}

{"=" * 80}

📝 MOVIE INFORMATION:
{results.get("SynopsisAgent", "N/A")}

{"=" * 80}

⭐ CRITICAL RECEPTION:
{results.get("ReviewAgent", "N/A")}

{"=" * 80}

💵 BOX OFFICE PERFORMANCE:
{results.get("BoxOfficeAgent", "N/A")}

{"=" * 80}
        """

        logger.error(summary)

        logger.error("\n" + "=" * 80)
        logger.error("✅ Dynamic Agent Orchestration Completed")
        logger.error("=" * 80)

    await model_client.close()


if __name__ == "__main__":
    asyncio.run(main())
