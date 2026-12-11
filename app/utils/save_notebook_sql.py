from sqlalchemy.orm import Session

from app.models.api_model import Profile as JsonProfile
from app.models.sql_model import Code, MetaInstruction, Profile


def save_notebook_as_sql(
    project_id: int,
    json_profile: JsonProfile,
    session: Session,
    commit: bool = True,
):
    profile = Profile(
        project_id=project_id, name=json_profile.name, score=json_profile.score
    )
    for element in json_profile.code_elements:
        instruction = MetaInstruction(project_id=project_id, **element.labels)  # pyright: ignore[reportArgumentType]
        instruction.codes.append(Code(content=element.code))
        profile.meta_instructions.append(instruction)
    session.add(profile)
    if commit:
        session.commit()
