from products.models import Category

def navbar_context(request):
    nav_categories = Category.objects.filter(parent=None).prefetch_related('children')
    return {'nav_categories': nav_categories, 'cart_count': 0}