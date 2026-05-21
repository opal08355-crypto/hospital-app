import asyncio
from pathlib import Path

from .care_tool import build_intermediate_care


class CareMCPClient:
    def __init__(self, server_path: str | None = None) -> None:
        root_dir = Path(__file__).resolve().parents[3]
        default_server = root_dir / "mcp_server" / "server.py"
        self.server_path = str(server_path or default_server)

    async def _call_server(self, clinical_text: str) -> str:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        server_params = StdioServerParameters(
            command="python",
            args=[self.server_path],
        )

        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(
                    "recommend_intermediate_care",
                    {"clinical_text": clinical_text},
                )

        texts: list[str] = []
        for item in getattr(result, "content", []):
            text = getattr(item, "text", None)
            if text:
                texts.append(text)

        if texts:
            return "\n".join(texts).strip()

        return build_intermediate_care.invoke({"symptom_summary": clinical_text})

    def get_intermediate_care(self, clinical_text: str) -> str:
        try:
            return asyncio.run(self._call_server(clinical_text))
        except Exception:
            return build_intermediate_care.invoke({"symptom_summary": clinical_text})
