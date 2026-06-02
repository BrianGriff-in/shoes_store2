from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('admin-panel/',                              views.dashboard,           name='admin_dashboard'),

    # Users
    path('admin-panel/users/',                        views.user_list,           name='admin_user_list'),
    path('admin-panel/users/<int:pk>/toggle/',        views.user_toggle,         name='admin_user_toggle'),
    path('admin-panel/users/<int:pk>/delete/',        views.user_delete,         name='admin_user_delete'),

    # Staff
    path('admin-panel/staff/',                        views.staff_list,          name='admin_staff_list'),
    path('admin-panel/staff/create/',                 views.staff_create,        name='admin_staff_create'),
    path('admin-panel/staff/<int:pk>/edit/',          views.staff_edit,          name='admin_staff_edit'),
    path('admin-panel/staff/<int:pk>/delete/',        views.staff_delete,        name='admin_staff_delete'),

    # Leave
    path('admin-panel/leave/',                        views.leave_list,          name='admin_leave_list'),
    path('admin-panel/leave/<int:pk>/update/',        views.leave_update,        name='admin_leave_update'),

    # Complaints
    path('admin-panel/complaints/',                   views.complaint_list,      name='admin_complaint_list'),
    path('admin-panel/complaints/<int:pk>/',          views.complaint_detail,    name='admin_complaint_detail'),

    # Orders
    path('admin-panel/orders/',                       views.order_list,          name='admin_order_list'),
    path('admin-panel/orders/<int:pk>/',              views.order_detail,        name='admin_order_detail'),
    path('admin-panel/orders/<int:pk>/status/',       views.order_status_update, name='admin_order_status'),

    # Payments
    path('admin-panel/payments/',                     views.payment_list,        name='admin_payment_list'),
    path('admin-panel/payments/<int:pk>/confirm/',    views.payment_confirm,     name='admin_payment_confirm'),

    # Sales stats
    path('admin-panel/stats/',                        views.sales_stats,         name='admin_sales_stats'),

    # Admin management (super only)
    path('admin-panel/admins/',                       views.admin_list,          name='admin_list'),
    path('admin-panel/admins/create/',                views.admin_create,        name='admin_create'),
]