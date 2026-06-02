from django.db import models
from accounts.models import User
from products.models import ProductColor, ProductSize


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending',    'Pending'),
        ('processing', 'Processing'),
        ('delivered',  'Delivered'),
        ('cancelled',  'Cancelled'),
        ('refunded',   'Refunded'),
    ]
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    phone_number = models.CharField(max_length=20)
    location     = models.TextField()
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Order #{self.pk} — {self.user.username}'


class OrderItem(models.Model):
    order         = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product_color = models.ForeignKey(ProductColor, on_delete=models.SET_NULL, null=True)
    size          = models.ForeignKey(ProductSize, on_delete=models.SET_NULL, null=True)
    quantity      = models.PositiveIntegerField(default=1)
    price         = models.DecimalField(max_digits=10, decimal_places=2)
    discount      = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    def get_subtotal(self):
        discounted = self.price * (1 - self.discount / 100)
        return round(discounted * self.quantity, 2)

    def __str__(self):
        return f'{self.product_color} x{self.quantity}'


class Payment(models.Model):
    METHOD_CHOICES = [
        ('bakong', 'Bakong'),
        ('aba',    'ABA'),
        ('acleda', 'ACLEDA'),
        ('wing',   'Wing'),
    ]
    order      = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method     = models.CharField(max_length=20, choices=METHOD_CHOICES, default='bakong')
    qr_amount  = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Payment for Order #{self.order_id} — {self.method}'