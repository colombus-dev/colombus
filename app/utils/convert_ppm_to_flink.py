from app.constants import __TMP_ENCODING_MAPPING
from app.exceptions import InvalidPatternDefinitionException
from app.models.api_model import PatternGroup
from app.models.sql_model import MetaInstruction

MAX_REPEAT = 20


def to_quantifier(multiplicity: str) -> str:
    if multiplicity == "1":
        return ""
    if multiplicity in ("*", "+"):
        return f"{multiplicity}?"
    return f"{{{multiplicity}}}"


def convert_pattern_to_flink(
    groups: list[PatternGroup],
) -> tuple[dict[str, dict], str]:
    if len(groups) == 0:
        raise InvalidPatternDefinitionException("The pattern needs at least one group.")
    if all(group.multiplicity == "*" for group in groups):
        raise InvalidPatternDefinitionException(
            "The pattern needs at least one group that is not optional."
        )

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

        if (
            group.metaCharacters.startsWith or group.metaCharacters.endsWith
        ) and group.multiplicity == "*":
            raise InvalidPatternDefinitionException(
                "An anchored group cannot be optional."
            )
        if group.multiplicity.isdigit() and int(group.multiplicity) > MAX_REPEAT:
            raise InvalidPatternDefinitionException(
                f"A repeat count cannot exceed {MAX_REPEAT}."
            )
        unknown_steps = set(group.steps) - set(__TMP_ENCODING_MAPPING)
        if len(unknown_steps) > 0:
            raise InvalidPatternDefinitionException(
                f"Unknown steps {sorted(unknown_steps)}, expected one of: "
                f"{list(__TMP_ENCODING_MAPPING)}"
            )

        name = f"G{index}"
        step_filter = {"step": group.steps} if len(group.steps) > 0 else {}
        instruction_filter = {
            key: value
            for meta_instruction in group.metaInstructions or []
            for key, value in meta_instruction.items()
            if value is not None
        }
        unknown_keys = set(instruction_filter) - set(MetaInstruction.filter_keys())
        if len(unknown_keys) > 0:
            raise InvalidPatternDefinitionException(
                f"Unknown keys {sorted(unknown_keys)}, expected one of: "
                f"{MetaInstruction.filter_keys()}"
            )
        if group.metaCharacters.negate and len(instruction_filter) > 0:
            raise InvalidPatternDefinitionException(
                "negate cannot be combined with meta instructions."
            )

        filters[name] = {**step_filter, **instruction_filter}
        negate = "!" if group.metaCharacters.negate and len(group.steps) > 0 else ""
        terms.append(f"{negate}{name}{to_quantifier(group.multiplicity)}")

    pattern = " ".join(terms)
    if groups[0].metaCharacters.startsWith:
        pattern = f"^ {pattern}"
    if groups[-1].metaCharacters.endsWith:
        pattern = f"{pattern} $"
    return filters, pattern
