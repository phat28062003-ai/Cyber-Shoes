import strawberry
from typing import List, Optional
from store.models import Product as ProductModel, Category as CategoryModel

@strawberry.type
class CategoryType:
    id: int
    name: str
    slug: str

@strawberry.type
class ProductType:
    id: int
    name: str
    code: str
    description: str
    tech_specs: str
    price: float
    image_url: Optional[str]
    is_featured: bool
    category: Optional[CategoryType]

@strawberry.type
class Query:
    @strawberry.field
    def products(self) -> List[ProductType]:
        return ProductModel.objects.all()

    @strawberry.field
    def product(self, id: int) -> Optional[ProductType]:
        try:
            return ProductModel.objects.get(pk=id)
        except ProductModel.DoesNotExist:
            return None

    @strawberry.field
    def categories(self) -> List[CategoryType]:
        return CategoryModel.objects.all()

schema = strawberry.Schema(query=Query)
