"""第3回 宿題（発展a）: 演習の学習支援エージェントを Google ADK で組み立て直す。

指示（INSTRUCTIONS）とツール（tools.py の関数）は Pydantic AI 版と同じものを使い、
エージェントを組み立てる部分だけを ADK で書く。

    PYTHONPATH=. uv run --with google-adk adk run adk_agent/glossary_agent
"""

from google.adk.agents import Agent

from app import tools
from app.agent import INSTRUCTIONS
from app.config import MODEL

root_agent = Agent(
    model=MODEL,
    name="glossary_agent",
    description="AIE2026 の用語集と各回の要点を使って質問に答える学習支援エージェント",
    instruction=INSTRUCTIONS,
    tools=[tools.search_glossary, tools.get_lecture_summary],
)
