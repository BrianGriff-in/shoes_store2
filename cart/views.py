from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from products.models import ProductColor, ProductSize
from .models import Cart, CartItem
import json
from django.db.models import Sum


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    # guest cart via session
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def transfer_guest_cart(request, user):
    """Call this after login/register to merge guest cart into user cart."""
    if not request.session.session_key:
        return
    try:
        guest_cart = Cart.objects.get(session_key=request.session.session_key, user=None)
    except Cart.DoesNotExist:
        return

    user_cart, _ = Cart.objects.get_or_create(user=user)

    for guest_item in guest_cart.items.all():
        existing = user_cart.items.filter(
            product_color=guest_item.product_color,
            size=guest_item.size
        ).first()
        if existing:
            existing.quantity += guest_item.quantity
            existing.save()
        else:
            guest_item.cart = user_cart
            guest_item.save()

    guest_cart.delete()


def cart_view(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related(
        'product_color__product',
        'size'
    ).all()
    return render(request, 'cart/cart.html', {
        'cart': cart,
        'items': items,
        'total': cart.get_total(),
    })


@require_POST
def add_to_cart(request):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Login required'}, status=401)

    data = json.loads(request.body)
    color_id = data.get('product_color_id')
    size_id  = data.get('size_id')

    if not color_id or not size_id:
        return JsonResponse({'success': False, 'message': 'Select color and size'}, status=400)

    color = get_object_or_404(ProductColor, id=color_id, is_available=True)
    size  = get_object_or_404(ProductSize, id=size_id, is_available=True)

    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product_color=color,
        size=size,
        defaults={'quantity': 1}
    )
    if not created:
        item.quantity += 1
        item.save()

    # after item saved, now count
    cart_count = cart.items.aggregate(total=Sum('quantity'))['total'] or 0
    return JsonResponse({'success': True, 'cart_count': cart_count})


@require_POST
def update_cart(request):
    item_id  = request.POST.get('item_id')
    quantity = int(request.POST.get('quantity', 1))

    item = get_object_or_404(CartItem, id=item_id)

    # security — only owner can update
    cart = get_or_create_cart(request)
    if item.cart != cart:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    if quantity < 1:
        item.delete()
    else:
        item.quantity = quantity
        item.save()

    return JsonResponse({
        'success': True,
        'subtotal': str(item.get_subtotal()) if quantity >= 1 else '0',
        'total': str(cart.get_total()),
        'cart_count': cart.items.count(),
    })


@require_POST
def remove_from_cart(request):
    item_id = request.POST.get('item_id')
    item    = get_object_or_404(CartItem, id=item_id)

    cart = get_or_create_cart(request)
    if item.cart != cart:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    item.delete()
    return JsonResponse({
        'success': True,
        'total': str(cart.get_total()),
        'cart_count': cart.items.count(),
    })