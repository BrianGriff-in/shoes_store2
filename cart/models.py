from django.db import models
from accounts.models import User
from products.models import ProductColor, ProductSize

class Cart(models.Model):
    user        = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='cart')
    session_key = models.CharField(max_length=40, null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Cart — {self.user or self.session_key}'

    def get_total(self):
        return sum(item.get_subtotal() for item in self.items.all())

class CartItem(models.Model):
    cart          = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product_color = models.ForeignKey(ProductColor, on_delete=models.CASCADE)
    size          = models.ForeignKey(ProductSize, on_delete=models.CASCADE)
    quantity      = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f'{self.product_color} — {self.size.size_label} x{self.quantity}'

    def get_subtotal(self):
        price = self.product_color.product.price
        discount = self.product_color.product.discount
        final_price = price * (1 - discount / 100)
        return final_price * self.quantity