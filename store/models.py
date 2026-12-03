from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Tên danh mục')
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, verbose_name='Mô tả')
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'Danh mục'
        verbose_name_plural = 'Danh mục'

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='Danh mục')
    name = models.CharField(max_length=200, verbose_name='Tên giày')
    code = models.CharField(max_length=50, unique=True, verbose_name='Mã SKU')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Giá (VNĐ)')
    image_url = models.URLField(max_length=500, blank=True, null=True, verbose_name='URL Ảnh')
    description = models.TextField(verbose_name='Mô tả')
    tech_specs = models.TextField(verbose_name='Thông số công nghệ')
    is_featured = models.BooleanField(default=False, verbose_name='Nổi bật')
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'Mẫu giày'
        verbose_name_plural = 'Mẫu giày'

class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants', verbose_name='Mẫu giày')
    size = models.CharField(max_length=20, verbose_name='Size')
    color = models.CharField(max_length=50, verbose_name='Màu')
    stock = models.PositiveIntegerField(default=0, verbose_name='Tồn kho')
    def __str__(self): return f'{self.product.name} - Size {self.size} ({self.color})'
    class Meta:
        verbose_name = 'Biến thể giày'
        verbose_name_plural = 'Biến thể giày'

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=255, null=True, blank=True)
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    def subtotal(self): return self.variant.product.price * self.quantity

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    payment_method = models.CharField(max_length=20, default='COD')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'#TP{self.id} - {self.full_name}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    topic = models.CharField(max_length=30, default='design')
    content = models.TextField()
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

