from typing import Literal
from pydantic import BaseModel, Field, model_validator, ConfigDict

class SourceInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    url:str=Field(min_length=1,max_length=500)
    kind:Literal["video","caption"]="video"
    caption_format:Literal["srt","vtt","json"]|None=None
    caption_text:str|None=Field(default=None,max_length=500_000)
    authorized:bool=False
    @model_validator(mode="after")
    def check(self):
        if self.kind=="caption" and not (self.caption_format and self.caption_text):
            raise ValueError("Caption format and content required.")
        if self.kind=="video" and (self.caption_text or self.caption_format):
            raise ValueError("Video analysis cannot include a caption payload.")
        return self

class Question(BaseModel):
    model_config=ConfigDict(extra="forbid")
    question:str=Field(min_length=1,max_length=600)
    source_id:str|None=Field(default=None,max_length=36)
