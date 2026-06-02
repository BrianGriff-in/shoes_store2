from django.shortcuts import render, get_object_or_404
from .models import Product, Category, CarouselItem, Favourite
from staff.models import Promotion
from django.http import JsonResponse
import json
from django.contrib.auth.decorators import login_required



def home_view(request):
    categories = Category.objects.filter(parent=None).prefetch_related('children')
    products   = Product.objects.select_related('category') \
                                .prefetch_related('colors') \
                                .order_by('-created_at')[:12]

    carousel_db    = CarouselItem.objects.all()
    carousel_items = []
    for item in carousel_db:
        if item.type == 'category':
            try:
                cat = Category.objects.get(pk=item.ref_id)
                carousel_items.append({
                    'label': cat.name,
                    'sub':   f'Shop the best {cat.name} collection',
                    'url':   f'/products/?category={cat.pk}',
                    'image': item.image.url if item.image else '',
                })
            except Category.DoesNotExist:
                pass
        elif item.type == 'promotion':
            try:
                promo = Promotion.objects.get(pk=item.ref_id)
                carousel_items.append({
                    'label': promo.title,
                    'sub':   '',
                    'url':   '/products/',
                    'image': item.image.url if item.image else '',
                })
            except Promotion.DoesNotExist:
                pass

    return render(request, 'products/home.html', {
        'categories':     categories,
        'products':       products,
        'carousel_items': carousel_items,
    })

def product_list_view(request):
    products   = Product.objects.select_related('category') \
                                .prefetch_related('colors') \
                                .order_by('-created_at')
    categories = Category.objects.filter(parent=None).prefetch_related('children')

    category_id = request.GET.get('category')
    gender      = request.GET.get('gender')
    search      = request.GET.get('search', '').strip()

    if category_id:
        products = products.filter(category_id=category_id)
    if gender:
        products = products.filter(gender=gender)
    if search:
        products = products.filter(name__icontains=search)

    return render(request, 'products/product_list.html', {
        'products':      products,
        'categories':    categories,
        'gender_choices': Product.GENDER_CHOICES,
        'current_gender':   gender,
        'current_category': category_id,
        'current_search':   search,
    })

def product_detail_view(request, pk):
    product = get_object_or_404(
        Product.objects.select_related('category', 'stock')
                       .prefetch_related('colors__sizes'),
        pk=pk
    )
    return render(request, 'products/product_detail.html', {'product': product})

@login_required
def favourite_list_view(request):
    favourites = Favourite.objects.filter(user=request.user).select_related('product__category').prefetch_related('product__colors')
    return render(request, 'products/favourite_list.html', {'favourites': favourites})

@login_required
def favourite_add_view(request):
    if request.method == 'POST':
        data       = json.loads(request.body)
        product_id = data.get('product_id')
        product    = get_object_or_404(Product, pk=product_id)
        fav, created = Favourite.objects.get_or_create(user=request.user, product=product)
        if not created:
            fav.delete()
            return JsonResponse({'success': True, 'action': 'removed'})
        return JsonResponse({'success': True, 'action': 'added'})
    return JsonResponse({'success': False}, status=400)