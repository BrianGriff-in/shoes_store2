from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Order, OrderItem, Payment
from cart.models import Cart, CartItem
from products.models import Stock
import qrcode
import base64
from io import BytesIO


def generate_bakong_qr(amount):
    """Generate a simple QR code image with the amount as data."""
    qr = qrcode.make(f'BAKONG:AMOUNT:{amount}')
    buffer = BytesIO()
    qr.save(buffer, format='PNG')
    encoded = base64.b64encode(buffer.getvalue()).decode()
    return f'data:image/png;base64,{encoded}'


@login_required
def checkout_view(request):
    try:
        cart = Cart.objects.get(user=request.user)
        items = cart.items.select_related(
            'product_color__product', 'size'
        ).all()
    except Cart.DoesNotExist:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    if not items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    total = sum(
        item.product_color.product.price * (1 - item.product_color.product.discount / 100) * item.quantity
        for item in items
    )

    if request.method == 'POST':
        phone_number = request.POST.get('phone_number', '').strip()
        location     = request.POST.get('location', '').strip()
        method       = request.POST.get('method', 'bakong')

        if not phone_number or not location:
            messages.error(request, 'Phone number and location are required.')
            return render(request, 'orders/checkout.html', {
                'items': items, 'total': total
            })

        with transaction.atomic():
            # Create order
            order = Order.objects.create(
                user         = request.user,
                phone_number = phone_number,
                location     = location,
                total_amount = total,
                status       = 'pending',
            )

            # Create order items + decrease stock
            for item in items:
                product = item.product_color.product
                price   = product.price
                discount = product.discount

                OrderItem.objects.create(
                    order         = order,
                    product_color = item.product_color,
                    size          = item.size,
                    quantity      = item.quantity,
                    price         = price,
                    discount      = discount,
                )

                # Auto-decrease stock
                try:
                    stock = Stock.objects.get(product=product)
                    stock.quantity = max(0, stock.quantity - item.quantity)
                    stock.save()
                except Stock.DoesNotExist:
                    pass

            # Create payment record
            Payment.objects.create(
                order      = order,
                method     = method,
                qr_amount  = total,
            )

            # Clear cart
            cart.items.all().delete()

        return redirect('order_payment', pk=order.pk)

    return render(request, 'orders/checkout.html', {
        'items': items,
        'total': total,
    })


@login_required
def order_payment_view(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    payment = order.payment

    qr_image = None
    if payment.method == 'bakong':
        qr_image = generate_bakong_qr(payment.qr_amount)

    return render(request, 'orders/payment.html', {
        'order':    order,
        'payment':  payment,
        'qr_image': qr_image,
    })


@login_required
def order_list_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail_view(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product_color__product', 'items__size'),
        pk=pk, user=request.user
    )
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def order_cancel_view(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if request.method == 'POST':
        if order.status in ('pending', 'processing'):
            # Restore stock
            for item in order.items.select_related('product_color__product'):
                try:
                    stock = Stock.objects.get(product=item.product_color.product)
                    stock.quantity += item.quantity
                    stock.save()
                except Stock.DoesNotExist:
                    pass
            order.status = 'cancelled'
            order.save()
            messages.success(request, 'Order cancelled.')
        else:
            messages.error(request, 'This order cannot be cancelled.')
    return redirect('order_list')