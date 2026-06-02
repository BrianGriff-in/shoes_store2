from django.contrib import admin
from .models import Category, Product, ProductColor, ProductSize, Stock

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'parent']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'gender', 'discount', 'created_at']
    list_filter = ['gender', 'category']

@admin.register(ProductColor)
class ProductColorAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'color_name', 'is_available']

@admin.register(ProductSize)
class ProductSizeAdmin(admin.ModelAdmin):
    list_display = ['id', 'product_color', 'size_label', 'is_available']

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'quantity', 'updated_by', 'updated_at']