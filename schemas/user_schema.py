from pydantic import BaseModel

class UserBase(BaseModel):
    username: str
    role: str = "staff"

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True