import asyncio
import json
import streamlit as st

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

DATAPACK_ID = "4428131a-20eb-426c-9efb-3071d7fc804f"
CONVERSATION_ID = "a0fe920b55744985a3cf066462fef9fc"
AGENT_ID = "fraud_dashboard:untitled"
MEKO_URL = "https://mcp.mekodata.ai/mcp"


def parse_result(result):
    output = []

    for item in result.content:
        if not hasattr(item, "text"):
            continue

        try:
            data = json.loads(item.text)
        except (json.JSONDecodeError, TypeError):
            continue

        results = data.get("results", [])

        if isinstance(results, dict):
            results = results.get("knowledge_base", [])

        for entry in results:
            if not isinstance(entry, dict):
                continue

            if "chunk_text" in entry:
                output.append(entry["chunk_text"])

            elif "memory" in entry:
                output.append("Stored fraud memory: " + entry["memory"])

    return output


async def _search():
    api_key = st.secrets["MEKO_API_KEY"]
    headers = {"Authorization": f"Bearer {api_key}"}

    async with streamablehttp_client(
        MEKO_URL, headers=headers
    ) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            queries = [
                "account takeover detection shared rules risk decisions agent responsibilities",
                "correlate new device login account recovery password reset suspicious transaction across customer accounts",
                "fraud patterns account takeover new device password reset unusual location cross-channel signals"
            ]

            results = []

            for query in queries:
                response = await session.call_tool(
                    "knowledgebase_search",
                    arguments={
                        "query": query,
                        "conversation_id": CONVERSATION_ID,
                        "datapack_id": DATAPACK_ID,
                        "limit": 10
                    }
                )
                results.extend(parse_result(response))

            memory_result = await session.call_tool(
                "memory_search",
                arguments={
                    "query": queries[2],
                    "conversation_id": CONVERSATION_ID,
                    "datapack_id": DATAPACK_ID,
                    "agent_id": AGENT_ID,
                    "limit": 10
                }
            )

            results.extend(parse_result(memory_result))

            return list(dict.fromkeys(results))


def get_shared_knowledge():
    return asyncio.run(_search())
