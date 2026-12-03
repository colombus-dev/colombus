import httpx

from app.settings import get_settings

FLINK_GATEWAY_TIMEOUT = 60 * 2
settings = get_settings()


async def execute_pattern(
    project_id: int, filters: dict[str, dict], pattern: str
) -> list[dict]:
    async with httpx.AsyncClient(
        base_url=settings.flink_gateway_api_url_prefix
    ) as client:
        response = await client.post(
            "/execute",
            json={"project_id": project_id, "filters": filters, "pattern": pattern},
            timeout=FLINK_GATEWAY_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()
