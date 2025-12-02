# from pydantic import BaseModel, EmailStr

# class UserCreate(BaseModel):
#     email: EmailStr
#     password: str

# class UserResponse(BaseModel):
#     id: int
#     email: EmailStr

#     class Config:
#         from_attributes = True




from pydantic import BaseModel, EmailStr
from uuid import UUID

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False

class UserLogin(BaseModel):
    email: EmailStr  
    password: str
    remember_me: bool = False

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    is_active: bool
    
    class Config:
        from_attributes = True  