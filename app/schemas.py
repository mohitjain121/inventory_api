from pydantic import BaseModel

class ProductBase(BaseModel):
    name: str
    price: float
    quantity: int

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    email: str

# class LoginRequest(BaseModel):
#     email: str
#     password: str

class Token(BaseModel):
    access_token: str
    token_type: str
