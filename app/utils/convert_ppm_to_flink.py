from app.exceptions import InvalidPatternDefinitionException
from app.models.api_model import PatternGroup

META_INSTRUCTION_COLUMNS = {
    "algoFamily": "algorithm_family",
    "algoName": "algorithm_name",
    "library": "library",
    "function": "function",
}


def to_quantifier(multiplicity: str) -> str:
    if multiplicity == "1":
        return ""
    if multiplicity in ("*", "+"):
        return multiplicity
    return f"{{{multiplicity}}}"


def convert_pattern_to_flink(
    groups: list[PatternGroup],
) -> tuple[dict[str, dict], str]:
    if len(groups) == 0:
        raise InvalidPatternDefinitionException("The pattern needs at least one group.")

    filters: dict[str, dict] = {}
    terms: list[str] = []
    for index, group in enumerate(groups):
        if group.metaCharacters.startsWith and index != 0:
            raise InvalidPatternDefinitionException(
                "startsWith is only valid on the first group."
            )
        if group.metaCharacters.endsWith and index != len(groups) - 1:
            raise InvalidPatternDefinitionException(
                "endsWith is only valid on the last group."
            )

        name = f"G{index}"
        step_filter = {"step": group.steps} if len(group.steps) > 0 else {}
        quantifier = to_quantifier(group.multiplicity)
        meta_instructions = [
            meta_instruction.model_dump(exclude_none=True)
            for meta_instruction in (group.metaInstructions or [])
            if group.multiplicity == "1"
        ]
        meta_instructions = [mi for mi in meta_instructions if len(mi) > 0]

        filters[name] = step_filter
        if len(meta_instructions) == 0:
            negate = "!" if group.metaCharacters.negate and len(group.steps) > 0 else ""
            is_open_ended = quantifier in ("*", "+")
            reluctant = "?" if len(group.steps) == 0 and is_open_ended else ""
            terms.append(f"{negate}{name}{quantifier}{reluctant}")
            continue

        if group.metaCharacters.negate:
            raise InvalidPatternDefinitionException(
                "negate cannot be combined with meta instructions."
            )
        chain = []
        for position, meta_instruction in enumerate(meta_instructions):
            chain_name = f"{name}M{position}"
            filters[chain_name] = {
                **step_filter,
                **{
                    META_INSTRUCTION_COLUMNS[key]: value
                    for key, value in meta_instruction.items()
                },
            }
            chain.append(chain_name)
        terms.append(f"{name}*? " + f" {name}*? ".join(chain) + f" {name}*")

    pattern = " ".join(terms)
    if groups[0].metaCharacters.startsWith:
        pattern = f"^ {pattern}"
    if groups[-1].metaCharacters.endsWith:
        pattern = f"{pattern} $"
    return filters, pattern
