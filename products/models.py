from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='children')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'

class Product(models.Model):
    GENDER_CHOICES = [('male', 'Male'), ('female', 'Female'), ('kids', 'Kids')]

    name        = models.CharField(max_length=200)
    category    = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount    = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    gender      = models.CharField(max_length=10, choices=GENDER_CHOICES)
    image       = models.ImageField(upload_to='products/', null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def is_on_sale(self):
        return self.discount > 0

class ProductColor(models.Model):
    product      = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='colors')
    color_name   = models.CharField(max_length=50)   # e.g. "Red", "Navy Blue"
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.product.name} — {self.color_name}'

class ProductSize(models.Model):
    product_color = models.ForeignKey(ProductColor, on_delete=models.CASCADE, related_name='sizes')
    size_label    = models.CharField(max_length=20)   # e.g. "40", "42", "XL"
    is_available  = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.product_color} — {self.size_label}'

class Stock(models.Model):
    product    = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='stock')
    quantity   = models.PositiveIntegerField(default=0)
    updated_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.product.name} — qty: {self.quantity}'

class CarouselItem(models.Model):
    TYPE_CHOICES = [('category', 'Category'), ('promotion', 'Promotion')]
    type          = models.CharField(max_length=20, choices=TYPE_CHOICES)
    ref_id        = models.PositiveIntegerField()
    display_order = models.PositiveIntegerField(default=0)
    image         = models.ImageField(upload_to='carousel/', null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order']

    def __str__(self):
        return f'{self.type} — {self.ref_id}'


class Favourite(models.Model):
    user    = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='favourites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favourited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f'{self.user.username} → {self.product.name}'