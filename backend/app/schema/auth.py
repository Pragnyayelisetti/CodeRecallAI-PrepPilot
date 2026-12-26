from datetime import datetime
import re
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, StrictBool, field_validator


class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    created_at: datetime
    full_name: str = ""
    github_url: str = ""
    model_config = ConfigDict(from_attributes=True)


class CodeRequest(BaseModel):
    email: EmailStr
    purpose: Literal["signup", "login", "recover"]
    password: SecretStr | None = Field(default=None, max_length=128)


class Proof(BaseModel):
    email: EmailStr
    purpose: Literal["signup", "login", "recover"]
    code: str = Field(pattern=r"^[0-9]{6}$")
    remember: StrictBool = True


class PasswordSetup(BaseModel):
    email: EmailStr
    password: SecretStr = Field(max_length=128)
    remember: StrictBool = True


class Registration(PasswordSetup):
    full_name: str = Field(min_length=1, max_length=80)
    stage: Literal["Student", "Graduate", "Professional", "Career change"]
    organization: str = Field(default="", max_length=120)
    leetcode: str = Field(min_length=1, max_length=50)
    codechef: str = Field(min_length=1, max_length=50)
    codeforces: str = Field(min_length=1, max_length=50)
    github_url: str = Field(min_length=1, max_length=100)
    role: str
    interests: list[str] = Field(max_length=2)
    terms: StrictBool
    terms_version: str
    gmail: StrictBool = False

    @field_validator("github_url")
    @classmethod
    def profile_url(cls, value: str) -> str:
        match = re.fullmatch(
            r"https://(?:www\.)?github\.com/([a-z0-9](?:-?[a-z0-9]){0,38})/?",
            value.strip(), re.I | re.ASCII,
        )
        reserved = {"login", "signup", "settings", "orgs", "features", "explore",
                    "topics", "marketplace", "issues", "pulls", "search", "about",
                    "pricing", "trending", "dashboard", "notifications", "new"}
        if not match or len(match[1]) > 39 or match[1].lower() in reserved:
            raise ValueError("Use your GitHub profile URL, such as https://github.com/your-name.")
        return "https://github.com/" + match[1]
