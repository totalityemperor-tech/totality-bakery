from pydantic import BaseModel, ConfigDict, Field

class LoginIn(BaseModel):
    email: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProductIn(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    description: str = Field(default="", max_length=4000)
    price_naira: float = Field(gt=0, le=100000000)
    category_id: int | None = None
    image_url: str = ""
    available: bool = True
    featured: bool = False

class ProductOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str
    price_kobo: int
    image_url: str
    category_id: int | None
    category_name: str = ""
    available: bool
    featured: bool
    model_config = ConfigDict(from_attributes=True)

class CategoryIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)

class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    model_config = ConfigDict(from_attributes=True)

class PostIn(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    body: str = Field(min_length=2, max_length=10000)
    image_url: str = ""
    published: bool = True

class PostOut(BaseModel):
    id: int
    title: str
    body: str
    image_url: str
    published: bool
    model_config = ConfigDict(from_attributes=True)

class MessageIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(default="", max_length=255)
    message: str = Field(min_length=5, max_length=3000)

class MessageOut(BaseModel):
    id: int
    name: str
    email: str
    message: str
    status: str
    model_config = ConfigDict(from_attributes=True)
