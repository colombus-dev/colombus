from datetime import datetime
from typing import Annotated, Optional

from pydantic import (
    BaseModel,
    Field,
    PlainSerializer,
    StringConstraints,
    field_serializer,
    model_validator,
)

from app.constants import DEFAULT_STEP, STEPS
from app.exceptions import UnsupportedTaxonomyException
from app.models.sql_model import MetaInstruction

IdStr = Annotated[int, PlainSerializer(str, return_type=str, when_used="json")]

# Profile Graph


class CodeNode(BaseModel):
    id: int
    content: str


class MetaInstructionNode(BaseModel):
    id: int
    library: str | None
    function: str | None
    algorithm_family: str | None
    algorithm_name: str | None
    metric: str | None
    data_action: str | None
    composite_action: str | None
    codes: list[CodeNode]


class StepNode(BaseModel):
    name: str
    meta_instructions: list[MetaInstructionNode]


class ProfileNodes(BaseModel):
    id: IdStr
    name: str
    steps: list[StepNode]


# Profile JSON


class ProfileMetadata(BaseModel):
    version: str
    generation_date: datetime

    @field_serializer("generation_date", when_used="json")
    def serialize_generation_date_as_str(self, generation_date: datetime):
        return str(generation_date)


class Annotation(BaseModel):
    key: str
    value: str


class CodeElement(BaseModel):
    start_line: int
    start_col: int
    end_line: int
    end_col: int
    code: str
    annotations: list[Annotation]

    @property
    def labels(self) -> dict[str, str]:
        keys = MetaInstruction.filter_keys()
        return {
            MetaInstruction.step.key: DEFAULT_STEP,
            **{
                a.key: a.value
                for a in self.annotations
                if a.key in keys and a.value != ""
            },
        }

    @model_validator(mode="after")
    def validate_step(self) -> "CodeElement":
        step = self.labels[MetaInstruction.step.key]
        if step not in STEPS:
            raise UnsupportedTaxonomyException(STEPS)
        return self


class Profile(BaseModel):
    name: str
    profile_metadata: ProfileMetadata = Field(
        alias="metadata"
    )  # use alias to avoid confusion with aql_model inherited metadata
    code_elements: list[CodeElement]
    score: Optional[float] = Field(default=None)


# Pattern/PPM


class PpmResult(BaseModel):
    profile_id: IdStr
    profile_name: str


class Pattern(BaseModel):
    name: str
    groups: list["PatternGroup"] | None = Field(default=None)


class PatternWithDSLApi(Pattern):
    dsl_content: str


class SavedPattern(PatternWithDSLApi):
    id: IdStr


class PatternMetaCharacters(BaseModel):
    startsWith: bool
    endsWith: bool
    negate: bool


PatternMetaInstruction = dict[str, Optional[str]]


class PatternGroup(BaseModel):
    name: str
    steps: list[str]
    multiplicity: Annotated[str, StringConstraints(pattern=r"^(\*|\+|[1-9][0-9]*)$")]
    metaInstructions: Optional[list[PatternMetaInstruction]] = Field(default=None)
    metaCharacters: PatternMetaCharacters
    subpattern: Optional["Pattern"] = Field(default=None)
