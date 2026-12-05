from pydantic import BaseModel, ConfigDict, Field


#inpute Scyema
class Blogcreate(BaseModel):
    title: str
    content: str

class BlogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str = Field(validation_alias="body")