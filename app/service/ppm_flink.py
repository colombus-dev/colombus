import logging

import httpx

from app.exceptions import (
    FlinkDisabledException,
    FlinkGatewayUnavailableException,
    InvalidPatternDefinitionException,
)
from app.models.api_model import PatternGroup, PpmResult
from app.service.flink_gateway import execute_pattern
from app.settings import get_settings
from app.utils.convert_ppm_to_flink import convert_pattern_to_flink
from app.utils.flatten_pattern import flatten_pattern

logger = logging.getLogger(__name__)


async def run_ppm_flink(
    project_id: int, pattern: list[PatternGroup]
) -> list[PpmResult]:
    if not get_settings().is_flink_enabled:
        raise FlinkDisabledException()

    filters, flink_pattern = convert_pattern_to_flink(flatten_pattern(pattern))

    try:
        matches = await execute_pattern(project_id, filters, flink_pattern)
    except httpx.HTTPStatusError as exc:
        try:
            detail = exc.response.json().get("detail", exc.response.text)
        except ValueError:
            detail = exc.response.text
        if exc.response.status_code == 400:
            raise InvalidPatternDefinitionException(detail)
        logger.error(f"Flink gateway error: {detail}")
        raise FlinkGatewayUnavailableException()
    except httpx.HTTPError as exc:
        logger.error(f"Flink gateway unreachable: {exc}")
        raise FlinkGatewayUnavailableException()

    return [
        PpmResult(
            profile_id=match["id"],
            profile_name=match["name"],
            occurrences=match["occurrences"],
        )
        for match in matches
    ]
