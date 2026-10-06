from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class Relation(str, Enum):
    friend = "Friend"
    parent = "Parent"
    sibling = "Sibling"
    partner = "Partner"
    child = "Child"
    colleague = "Colleague"
    boss = "Boss"
    relative = "Relative"
    teacher = "Teacher"
    other = "Other"


class Occasion(str, Enum):
    birthday = "Birthday"
    anniversary = "Anniversary"
    wedding = "Wedding"
    raksha_bandhan = "Raksha Bandhan"
    eid = "Eid"
    christmas = "Christmas"
    housewarming = "Housewarming"
    farewell = "Farewell"
    graduation = "Graduation"
    thank_you = "Thank You"
    other = "Other"


class GiftRequest(BaseModel):
    name: Optional[str] = Field(None, max_length=60)
    age: int = Field(..., ge=1, le=110)
    gender: Optional[str] = Field(None, max_length=30)
    relation: Relation
    occasion: Occasion
    budget_min: int = Field(0, ge=0)
    budget_max: int = Field(..., ge=100, description="INR")
    interests: list[str] = Field(default_factory=list, max_length=15)
    likes: Optional[str] = Field(None, max_length=500)
    dislikes: Optional[str] = Field(None, max_length=500)
    exclude_gifts: list[str] = Field(default_factory=list, description="previously shown, for refine")

    @model_validator(mode="after")
    def _budget_order(self):
        if self.budget_min > self.budget_max:
            raise ValueError("budget_min cannot exceed budget_max")
        return self


class Gift(BaseModel):
    name: str
    category: str
    estimated_price_inr: int
    why_it_fits: str = ""
    personalization_tip: str = ""
    search_query: str = ""

    @model_validator(mode="after")
    def _default_query(self):
        self.search_query = self.search_query or self.name
        return self


class LLMOutput(BaseModel):
    gifts: list[Gift]


class GiftResponse(BaseModel):
    gifts: list[Gift]
    dropped: int = 0
    model: str
