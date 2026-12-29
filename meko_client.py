
import asyncio
import json
import streamlit as st

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

RAW_SIGNALS_ID = "64775b48-3211-4aa7-9201-b9b4d8112619"
CONFIRMED_FRAUD_ID = "82b9df91-0e88-4d39-845c-a82763046f75"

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

            results = []

            datapacks = [
                (
                    "RAW SIGNALS",
                    RAW_SIGNALS_ID,
                    "unverified suspicious activity new device failed login password reset unusual location"
                ),
                (
                    "CONFIRMED FRAUD",
                    CONFIRMED_FRAUD_ID,
                    "confirmed account takeover fraud patterns evidence verified outcome"
                ),
            ]

            for label, datapack_id, query in datapacks:
                response = await session.call_tool(
                    "knowledgebase_search",
                    arguments={
                        "query": query,
                        "conversation_id": CONVERSATION_ID,
                        "datapack_id": datapack_id,
                        "limit": 10
                    }
                )

                results.append(f"--- {label} DATAPACK ---")
                results.extend(parse_result(response))

                memory_result = await session.call_tool(
                    "memory_search",
                    arguments={
                        "query": query,
                        "conversation_id": CONVERSATION_ID,
                        "datapack_id": datapack_id,
                        "agent_id": AGENT_ID,
                        "limit": 10
                    }
                )

                results.extend(parse_result(memory_result))

            return list(dict.fromkeys(results))


def get_shared_knowledge():
    return asyncio.run(_search())
