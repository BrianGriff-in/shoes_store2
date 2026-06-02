from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from functools import wraps
from accounts.models import User
from products.models import Product, Category, Stock
from orders.models import Order, OrderItem, Payment
from staff.models import LeaveRequest, Promotion, Complaint


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'admin':
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Dashboard ──────────────────────────────────────
@admin_required
def dashboard(request):
    total_orders   = Order.objects.count()
    total_revenue  = Order.objects.filter(status='delivered').aggregate(
                       total=Sum('total_amount'))['total'] or 0
    total_users    = User.objects.filter(role='user').count()
    total_staff    = User.objects.filter(role='staff').count()
    total_products = Product.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    pending_leaves = LeaveRequest.objects.filter(status='pending').count()
    pending_complaints = Complaint.objects.filter(status='pending').count()
    low_stock      = Stock.objects.filter(quantity__lte=5).select_related('product')
    recent_orders  = Order.objects.select_related('user').order_by('-created_at')[:8]

    best_selling = OrderItem.objects.values(
        'product_color__product__name',
        'product_color__product__id'
    ).annotate(total_sold=Sum('quantity')).order_by('-total_sold')[:5]

    return render(request, 'admin_dashboard/dashboard.html', {
        'total_orders':        total_orders,
        'total_revenue':       total_revenue,
        'total_users':         total_users,
        'total_staff':         total_staff,
        'total_products':      total_products,
        'pending_orders':      pending_orders,
        'pending_leaves':      pending_leaves,
        'pending_complaints':  pending_complaints,
        'low_stock':           low_stock,
        'recent_orders':       recent_orders,
        'best_selling':        best_selling,
    })


# ── Users ──────────────────────────────────────────
@admin_required
def user_list(request):
    users = User.objects.filter(role='user').order_by('-created_at')
    return render(request, 'admin_dashboard/user_list.html', {'users': users})

@admin_required
def user_toggle(request, pk):
    user = get_object_or_404(User, pk=pk, role='user')
    if request.method == 'POST':
        user.is_active = not user.is_active
        user.save()
        messages.success(request, f'User {"activated" if user.is_active else "deactivated"}.')
    return redirect('admin_user_list')

@admin_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk, role='user')
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'User deleted.')
        return redirect('admin_user_list')
    return render(request, 'admin_dashboard/confirm_delete.html', {
        'object': user, 'type': 'User'
    })


# ── Staff ──────────────────────────────────────────
@admin_required
def staff_list(request):
    staff = User.objects.filter(role='staff').order_by('-created_at')
    return render(request, 'admin_dashboard/staff_list.html', {'staff': staff})

@admin_required
def staff_create(request):
    if request.method == 'POST':
        username     = request.POST.get('username')
        password     = request.POST.get('password')
        display_name = request.POST.get('display_name', '')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'admin_dashboard/staff_form.html')
        User.objects.create_user(
            username=username,
            password=password,
            display_name=display_name,
            role='staff',
        )
        messages.success(request, f'Staff "{username}" created.')
        return redirect('admin_staff_list')
    return render(request, 'admin_dashboard/staff_form.html')

@admin_required
def staff_edit(request, pk):
    staff = get_object_or_404(User, pk=pk, role='staff')
    if request.method == 'POST':
        staff.display_name     = request.POST.get('display_name', '')
        staff.incentive        = request.POST.get('incentive') or 0
        staff.holiday_balance  = request.POST.get('holiday_balance') or 0
        if request.POST.get('password'):
            staff.set_password(request.POST.get('password'))
        staff.save()
        messages.success(request, 'Staff updated.')
        return redirect('admin_staff_list')
    return render(request, 'admin_dashboard/staff_form.html', {'staff': staff})

@admin_required
def staff_delete(request, pk):
    staff = get_object_or_404(User, pk=pk, role='staff')
    if request.method == 'POST':
        staff.delete()
        messages.success(request, 'Staff deleted.')
        return redirect('admin_staff_list')
    return render(request, 'admin_dashboard/confirm_delete.html', {
        'object': staff, 'type': 'Staff'
    })


# ── Leave ──────────────────────────────────────────
@admin_required
def leave_list(request):
    leaves = LeaveRequest.objects.select_related('staff').order_by('-created_at')
    return render(request, 'admin_dashboard/leave_list.html', {'leaves': leaves})

@admin_required
def leave_update(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ('approved', 'rejected'):
            leave.status = status
            leave.save()
            messages.success(request, f'Leave request {status}.')
    return redirect('admin_leave_list')


# ── Complaints ─────────────────────────────────────
@admin_required
def complaint_list(request):
    complaints = Complaint.objects.select_related('user').order_by('-created_at')
    return render(request, 'admin_dashboard/complaint_list.html', {'complaints': complaints})

@admin_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        reply = request.POST.get('reply', '').strip()
        if reply:
            complaint.reply      = reply
            complaint.replied_by = request.user
            complaint.status     = 'replied'
            complaint.save()
            messages.success(request, 'Reply sent.')
        return redirect('admin_complaint_detail', pk=pk)
    return render(request, 'admin_dashboard/complaint_detail.html', {'complaint': complaint})


# ── Orders ─────────────────────────────────────────
@admin_required
def order_list(request):
    orders = Order.objects.select_related('user').order_by('-created_at')
    return render(request, 'admin_dashboard/order_list.html', {'orders': orders})

@admin_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('user', 'payment')
                     .prefetch_related('items__product_color__product', 'items__size'),
        pk=pk
    )
    return render(request, 'admin_dashboard/order_detail.html', {'order': order})

@admin_required
def order_status_update(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ('pending', 'processing', 'delivered', 'cancelled', 'refunded'):
            order.status = status
            order.save()
            messages.success(request, f'Order #{pk} updated to {status}.')
    return redirect('admin_order_detail', pk=pk)


# ── Payments ───────────────────────────────────────
@admin_required
def payment_list(request):
    payments = Payment.objects.select_related('order__user').order_by('-created_at')
    return render(request, 'admin_dashboard/payment_list.html', {'payments': payments})

@admin_required
def payment_confirm(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    if request.method == 'POST':
        payment.is_confirmed  = True
        payment.save()
        payment.order.status  = 'processing'
        payment.order.save()
        messages.success(request, f'Payment confirmed for Order #{payment.order_id}.')
    return redirect('admin_payment_list')


# ── Sales Stats (AJAX) ─────────────────────────────
@admin_required
def sales_stats(request):
    period = request.GET.get('period', 'month')
    now    = timezone.now()

    if period == 'day':
        since = now - timedelta(days=1)
    elif period == 'week':
        since = now - timedelta(weeks=1)
    elif period == 'year':
        since = now - timedelta(days=365)
    else:
        since = now - timedelta(days=30)

    orders  = Order.objects.filter(created_at__gte=since)
    revenue = orders.filter(status='delivered').aggregate(
                total=Sum('total_amount'))['total'] or 0

    best_selling = list(OrderItem.objects.filter(
        order__created_at__gte=since
    ).values(
        'product_color__product__name',
        'product_color__product__id'
    ).annotate(total_sold=Sum('quantity')).order_by('-total_sold')[:10])

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'period':       period,
            'revenue':      str(revenue),
            'order_count':  orders.count(),
            'best_selling': best_selling,
        })

    return render(request, 'admin_dashboard/sales_stats.html', {
        'period':       period,
        'revenue':      revenue,
        'order_count':  orders.count(),
        'best_selling': best_selling,
    })


# ── Admin Management (super only) ─────────────────
@admin_required
def admin_list(request):
    if not request.user.is_super:
        messages.error(request, 'Only the super admin can manage admins.')
        return redirect('admin_dashboard')
    admins = User.objects.filter(role='admin').order_by('-created_at')
    return render(request, 'admin_dashboard/admin_list.html', {'admins': admins})

@admin_required
def admin_create(request):
    if not request.user.is_super:
        return redirect('admin_dashboard')
    if request.method == 'POST':
        username     = request.POST.get('username')
        password     = request.POST.get('password')
        display_name = request.POST.get('display_name', '')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'admin_dashboard/admin_form.html')
        User.objects.create_user(
            username=username,
            password=password,
            display_name=display_name,
            role='admin',
            is_super=False,
        )
        messages.success(request, f'Admin "{username}" created.')
        return redirect('admin_list')
    return render(request, 'admin_dashboard/admin_form.html')