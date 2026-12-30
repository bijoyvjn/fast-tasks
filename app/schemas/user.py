from datetime import datetime
from typing import Annotated
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator, model_validator


# 1. Custom Reusable Type: automatically strips whitespace on any string using it!
StrippedStr = Annotated[str, AfterValidator(lambda v: v.strip())]


class UserCreate(BaseModel):
    email: StrippedStr = Field(max_length=255, examples=["bijoy@example.com"])
    full_name: StrippedStr = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=64)
    confirm_password: str

    # 2. Field Validator: runs on a single field (lowercases & validates email)
    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: str) -> str:
        value = value.lower()
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Please provide a valid email address")
        return value

    # 3. Model Validator: runs AFTER all fields are parsed (cross-field checks!)
    @model_validator(mode="after")
    def passwords_must_match(self):
        if self.password != self.confirm_password:
            raise ValueError("password and confirm_password do not match")
        return self


class UserUpdate(BaseModel):
    full_name: StrippedStr | None = Field(default=None, min_length=2, max_length=120)
    is_active: bool | None = None


class UserRead(BaseModel):
    id: int
    email: str
    # serialization_alias lets Python read orm_user.full_name, while JSON outputs "fullName" if by_alias=True!
    full_name: str = Field(serialization_alias="fullName")
    is_active: bool
    created_at: datetime

    # Replaces Pydantic v1's "orm_mode = True" — lets Pydantic read SQLAlchemy ORM objects!
    model_config = ConfigDict(from_attributes=True)