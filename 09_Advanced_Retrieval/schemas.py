
from pydantic import BaseModel, Field
from typing import List

class Persona(BaseModel):
    """
    Represents one persona, with its name and a brief description.
    """
    name: str = Field(..., description="The persona’s name")
    description: str = Field(..., description="A short description of this persona")

class PersonaThemesMapping(BaseModel):
    """
    The mapping object returned by the LLM:
    - Personas: a list of Persona dicts (name + description)
    """
    Personas: List[Persona]
