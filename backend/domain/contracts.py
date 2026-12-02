from typing import Annotated

from pydantic import BaseModel, Field

Code=Annotated[str,Field(min_length=3,max_length=32,pattern=r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")]


class WatchIn(BaseModel):
    reference: Code
    table_code: Code
    role_code: Code
    elapsed: int=Field(ge=4,le=40)
    grace: int=Field(ge=1,le=10)


class ArrivalIn(BaseModel):
    minute: int=Field(ge=0,le=90)


class ActivateIn(BaseModel):
    reader: Code


class HandoffIn(BaseModel):
    cue_line: int=Field(ge=1,le=999)
