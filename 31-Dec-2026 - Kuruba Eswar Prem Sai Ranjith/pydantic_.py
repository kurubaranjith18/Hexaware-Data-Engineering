from pydantic import BaseModel,Field,ConfigDict, field_validator
class Product(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=3, max_length=50)
    price: float = Field(gt=0)
    stock: int = Field(ge=0, le=1000)

p = Product(
    id=1,
    name="Laptop",
    price=65000,
    stock=100
)

print(p)
print(p.price)
from pydantic import ValidationError

try:
    p = Product(
        id=-1,
        name="AB",
        price=-500,
        stock=2000
    )

except ValidationError as e:
    for error in e.errors():
        print(error["loc"], error["msg"])


class Product(BaseModel):
    name: str
    category: str

    @field_validator("category")
    @classmethod
    def validate_category(cls, value):
        allowed = ["Electronics", "Furniture", "Clothing"]

        if value not in allowed:
            raise ValueError("Invalid product category")

        return value

p = Product(name="Laptop", category="Electronics")

print(p)