from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import ProfileExistsException
from app.models.api_model import Profile as JsonProfile
from app.models.sql_model import Code, MetaInstruction, Profile


def build_profile(project_id: int, json_profile: JsonProfile) -> Profile:
    profile = Profile(
        project_id=project_id, name=json_profile.name, score=json_profile.score
    )
    for element in json_profile.code_elements:
        instruction = MetaInstruction(project_id=project_id, **element.labels)  # pyright: ignore[reportArgumentType]
        instruction.codes.append(Code(content=element.code))
        profile.meta_instructions.append(instruction)
    return profile


def save_profiles(
    project_id: int, json_profiles: list[JsonProfile], session: Session
) -> list[str]:
    names = [json_profile.name for json_profile in json_profiles]
    existing = session.scalars(
        select(Profile.name).where(
            Profile.project_id == project_id, Profile.name.in_(names)
        )
    ).all()
    repeated = [name for name, count in Counter(names).items() if count > 1]
    if len(existing) > 0 or len(repeated) > 0:
        raise ProfileExistsException(sorted({*existing, *repeated}))
    session.add_all(
        [build_profile(project_id, json_profile) for json_profile in json_profiles]
    )
    session.commit()
    return names
