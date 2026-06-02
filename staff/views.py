from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from functools import wraps
from products.models import Category, Product, ProductColor, ProductSize, Stock
from .models import LeaveRequest, Promotion, Message
from accounts.models import User
from products.models import Category, Product, ProductColor, ProductSize, Stock, CarouselItem
from orders.models import Order


def staff_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role not in ('staff', 'admin'):
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Dashboard ──────────────────────────────────────
# update dashboard stats
@staff_required
def dashboard(request):
    total_products   = Product.objects.count()
    total_categories = Category.objects.count()
    total_staff      = User.objects.filter(role='staff').count()
    leave_pending    = LeaveRequest.objects.filter(status='pending').count()
    total_orders     = Order.objects.count()
    pending_orders   = Order.objects.filter(status='pending').count()
    return render(request, 'staff/dashboard.html', {
        'total_products':   total_products,
        'total_categories': total_categories,
        'total_staff':      total_staff,
        'leave_pending':    leave_pending,
        'total_orders':     total_orders,
        'pending_orders':   pending_orders,
    })

# new views
@staff_required
def order_list(request):
    orders = Order.objects.select_related('user').order_by('-created_at')
    return render(request, 'staff/order_list.html', {'orders': orders})

@staff_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('user', 'payment')
                     .prefetch_related('items__product_color__product', 'items__size'),
        pk=pk
    )
    return render(request, 'staff/order_detail.html', {'order': order})

@staff_required
def order_status_update(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ('pending', 'processing', 'delivered', 'cancelled', 'refunded'):
            order.status = new_status
            order.save()
            messages.success(request, f'Order #{pk} status updated to {new_status}.')
    return redirect('staff_order_detail', pk=pk)

# ── Category CRUD ──────────────────────────────────
@staff_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'staff/category_list.html', {'categories': categories})

@staff_required
def category_create(request):
    if request.method == 'POST':
        parent_id = request.POST.get('parent_id') or None
        Category.objects.create(
            name      = request.POST.get('name'),
            parent_id = parent_id,
        )
        messages.success(request, 'Category created.')
        return redirect('staff_category_list')
    parents = Category.objects.filter(parent=None)
    return render(request, 'staff/category_form.html', {'parents': parents})

@staff_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.name      = request.POST.get('name')
        category.parent_id = request.POST.get('parent_id') or None
        category.save()
        messages.success(request, 'Category updated.')
        return redirect('staff_category_list')
    parents = Category.objects.filter(parent=None).exclude(pk=pk)
    return render(request, 'staff/category_form.html', {'category': category, 'parents': parents})

@staff_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted.')
        return redirect('staff_category_list')
    return render(request, 'staff/confirm_delete.html', {'object': category, 'type': 'Category'})


# ── Product CRUD ───────────────────────────────────
@staff_required
def product_list(request):
    products = Product.objects.select_related('category').all()
    return render(request, 'staff/product_list.html', {'products': products})

@staff_required
def product_create(request):
    if request.method == 'POST':
        product = Product.objects.create(
            name        = request.POST.get('name'),
            category_id = request.POST.get('category_id'),
            description = request.POST.get('description'),
            price       = request.POST.get('price'),
            discount    = request.POST.get('discount') or 0,
            gender      = request.POST.get('gender'),
        )
        if request.FILES.get('image'):
            product.image = request.FILES['image']
            product.save()
        messages.success(request, 'Product created.')
        return redirect('staff_product_list')
    categories = Category.objects.all()
    return render(request, 'staff/product_form.html', {'categories': categories})

@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.name        = request.POST.get('name')
        product.category_id = request.POST.get('category_id')
        product.description = request.POST.get('description')
        product.price       = request.POST.get('price')
        product.discount    = request.POST.get('discount') or 0
        product.gender      = request.POST.get('gender')
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        product.save()
        messages.success(request, 'Product updated.')
        return redirect('staff_product_list')
    categories = Category.objects.all()
    return render(request, 'staff/product_form.html', {'product': product, 'categories': categories})

@staff_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('staff_product_list')
    return render(request, 'staff/confirm_delete.html', {'object': product, 'type': 'Product'})


# ── ProductColor CRUD ──────────────────────────────
@staff_required
def color_list(request, product_pk):
    product = get_object_or_404(Product, pk=product_pk)
    colors  = product.colors.all()
    return render(request, 'staff/color_list.html', {'product': product, 'colors': colors})

@staff_required
def color_create(request, product_pk):
    product = get_object_or_404(Product, pk=product_pk)
    if request.method == 'POST':
        ProductColor.objects.create(
            product      = product,
            color_name   = request.POST.get('color_name'),
            is_available = request.POST.get('is_available') == 'on',
        )
        messages.success(request, 'Color added.')
        return redirect('staff_color_list', product_pk=product_pk)
    return render(request, 'staff/color_form.html', {'product': product})

@staff_required
def color_edit(request, pk):
    color = get_object_or_404(ProductColor, pk=pk)
    if request.method == 'POST':
        color.color_name   = request.POST.get('color_name')
        color.is_available = request.POST.get('is_available') == 'on'
        color.save()
        messages.success(request, 'Color updated.')
        return redirect('staff_color_list', product_pk=color.product_id)
    return render(request, 'staff/color_form.html', {'color': color, 'product': color.product})

@staff_required
def color_delete(request, pk):
    color = get_object_or_404(ProductColor, pk=pk)
    product_pk = color.product_id
    if request.method == 'POST':
        color.delete()
        messages.success(request, 'Color deleted.')
        return redirect('staff_color_list', product_pk=product_pk)
    return render(request, 'staff/confirm_delete.html', {'object': color, 'type': 'Color'})


# ── ProductSize CRUD ───────────────────────────────
@staff_required
def size_list(request, color_pk):
    color = get_object_or_404(ProductColor, pk=color_pk)
    sizes = color.sizes.all()
    return render(request, 'staff/size_list.html', {'color': color, 'sizes': sizes})

@staff_required
def size_create(request, color_pk):
    color = get_object_or_404(ProductColor, pk=color_pk)
    if request.method == 'POST':
        ProductSize.objects.create(
            product_color = color,
            size_label    = request.POST.get('size_label'),
            is_available  = request.POST.get('is_available') == 'on',
        )
        messages.success(request, 'Size added.')
        return redirect('staff_size_list', color_pk=color_pk)
    return render(request, 'staff/size_form.html', {'color': color})

@staff_required
def size_edit(request, pk):
    size = get_object_or_404(ProductSize, pk=pk)
    if request.method == 'POST':
        size.size_label   = request.POST.get('size_label')
        size.is_available = request.POST.get('is_available') == 'on'
        size.save()
        messages.success(request, 'Size updated.')
        return redirect('staff_size_list', color_pk=size.product_color_id)
    return render(request, 'staff/size_form.html', {'size': size, 'color': size.product_color})

@staff_required
def size_delete(request, pk):
    size = get_object_or_404(ProductSize, pk=pk)
    color_pk = size.product_color_id
    if request.method == 'POST':
        size.delete()
        messages.success(request, 'Size deleted.')
        return redirect('staff_size_list', color_pk=color_pk)
    return render(request, 'staff/confirm_delete.html', {'object': size, 'type': 'Size'})


# ── Stock ──────────────────────────────────────────
@staff_required
def stock_list(request):
    products = Product.objects.all()
    for product in products:
        Stock.objects.get_or_create(product=product, defaults={'updated_by': request.user, 'quantity': 0})
    stocks = Stock.objects.select_related('product', 'updated_by').all()
    return render(request, 'staff/stock_list.html', {'stocks': stocks})

@staff_required
def stock_edit(request, product_pk):
    product = get_object_or_404(Product, pk=product_pk)
    stock, _ = Stock.objects.get_or_create(product=product, defaults={'updated_by': request.user})
    if request.method == 'POST':
        stock.quantity   = request.POST.get('quantity')
        stock.updated_by = request.user
        stock.save()
        messages.success(request, 'Stock updated.')
        return redirect('staff_stock_list')
    return render(request, 'staff/stock_form.html', {'product': product, 'stock': stock})


# ── Leave Requests ─────────────────────────────────
@staff_required
def leave_list(request):
    leaves = LeaveRequest.objects.filter(staff=request.user).order_by('-created_at')
    return render(request, 'staff/leave_list.html', {'leaves': leaves})

@staff_required
def leave_create(request):
    if request.method == 'POST':
        LeaveRequest.objects.create(
            staff  = request.user,
            reason = request.POST.get('reason'),
        )
        messages.success(request, 'Leave request submitted.')
        return redirect('staff_leave_list')
    return render(request, 'staff/leave_form.html')


# ── Promotions ─────────────────────────────────────
@staff_required
def promotion_list(request):
    promotions = Promotion.objects.all().order_by('-created_at')
    return render(request, 'staff/promotion_list.html', {'promotions': promotions})

@staff_required
def promotion_create(request):
    if request.method == 'POST':
        Promotion.objects.create(
            title     = request.POST.get('title'),
            image     = request.FILES.get('image'),
            is_active = request.POST.get('is_active') == 'on',
            added_by  = request.user,
        )
        messages.success(request, 'Promotion created.')
        return redirect('staff_promotion_list')
    return render(request, 'staff/promotion_form.html')

@staff_required
def promotion_delete(request, pk):
    promo = get_object_or_404(Promotion, pk=pk)
    if request.method == 'POST':
        promo.delete()
        messages.success(request, 'Promotion deleted.')
        return redirect('staff_promotion_list')
    return render(request, 'staff/confirm_delete.html', {'object': promo, 'type': 'Promotion'})


# ── Messages ───────────────────────────────────────
@staff_required
def message_list(request):
    user_list = User.objects.filter(
        messages_received__staff=request.user
    ).distinct()
    return render(request, 'staff/message_list.html', {'user_list': user_list})

@staff_required
def message_thread(request, user_pk):
    user   = get_object_or_404(User, pk=user_pk)
    thread = Message.objects.filter(
        user=user, staff=request.user
    ).order_by('created_at')
    Message.objects.filter(user=user, staff=request.user, sender_role='user', is_read=False).update(is_read=True)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(
                user=user, staff=request.user,
                sender_role='staff', content=content
            )
        return redirect('staff_message_thread', user_pk=user_pk)
    return render(request, 'staff/message_thread.html', {'thread': thread, 'chat_user': user})

# ── Carousel ───────────────────────────────────────
@staff_required
def carousel_list(request):
    items = CarouselItem.objects.all()
    return render(request, 'staff/carousel_list.html', {'items': items})

@staff_required
def carousel_create(request):
    if request.method == 'POST':
        CarouselItem.objects.create(
            type          = request.POST.get('type'),
            ref_id        = request.POST.get('ref_id'),
            display_order = request.POST.get('display_order') or 0,
            image         = request.FILES.get('image'),   # ← add this
        )
        messages.success(request, 'Carousel item added.')
        return redirect('staff_carousel_list')
    categories = Category.objects.all()
    promotions = Promotion.objects.filter(is_active=True)
    return render(request, 'staff/carousel_form.html', {'categories': categories, 'promotions': promotions})

    
@staff_required
def carousel_delete(request, pk):
    item = get_object_or_404(CarouselItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Carousel item removed.')
        return redirect('staff_carousel_list')
    return render(request, 'staff/confirm_delete.html', {'object': item, 'type': 'Carousel Item'})