from django.urls import path
from . import views

urlpatterns = [
    path('staff/',                                  views.dashboard,        name='staff_dashboard'),

    # Category
    path('staff/categories/',                       views.category_list,    name='staff_category_list'),
    path('staff/categories/create/',                views.category_create,  name='staff_category_create'),
    path('staff/categories/<int:pk>/edit/',         views.category_edit,    name='staff_category_edit'),
    path('staff/categories/<int:pk>/delete/',       views.category_delete,  name='staff_category_delete'),

    # Product
    path('staff/products/',                         views.product_list,     name='staff_product_list'),
    path('staff/products/create/',                  views.product_create,   name='staff_product_create'),
    path('staff/products/<int:pk>/edit/',           views.product_edit,     name='staff_product_edit'),
    path('staff/products/<int:pk>/delete/',         views.product_delete,   name='staff_product_delete'),

    # Color
    path('staff/products/<int:product_pk>/colors/',         views.color_list,   name='staff_color_list'),
    path('staff/products/<int:product_pk>/colors/create/',  views.color_create, name='staff_color_create'),
    path('staff/colors/<int:pk>/edit/',                     views.color_edit,   name='staff_color_edit'),
    path('staff/colors/<int:pk>/delete/',                   views.color_delete, name='staff_color_delete'),

    # Size
    path('staff/colors/<int:color_pk>/sizes/',              views.size_list,    name='staff_size_list'),
    path('staff/colors/<int:color_pk>/sizes/create/',       views.size_create,  name='staff_size_create'),
    path('staff/sizes/<int:pk>/edit/',                      views.size_edit,    name='staff_size_edit'),
    path('staff/sizes/<int:pk>/delete/',                    views.size_delete,  name='staff_size_delete'),

    # Stock
    path('staff/stock/',                            views.stock_list,       name='staff_stock_list'),
    path('staff/stock/<int:product_pk>/edit/',      views.stock_edit,       name='staff_stock_edit'),

    # Leave
    path('staff/leave/',                            views.leave_list,       name='staff_leave_list'),
    path('staff/leave/create/',                     views.leave_create,     name='staff_leave_create'),

    # Promotions
    path('staff/promotions/',                       views.promotion_list,   name='staff_promotion_list'),
    path('staff/promotions/create/',                views.promotion_create, name='staff_promotion_create'),
    path('staff/promotions/<int:pk>/delete/',       views.promotion_delete, name='staff_promotion_delete'),

    # Messages
    path('staff/messages/',                         views.message_list,     name='staff_message_list'),
    path('staff/messages/<int:user_pk>/',           views.message_thread,   name='staff_message_thread'),
    #carousel
    path('staff/carousel/',                   views.carousel_list,   name='staff_carousel_list'),
    path('staff/carousel/create/',            views.carousel_create, name='staff_carousel_create'),
    path('staff/carousel/<int:pk>/delete/',   views.carousel_delete, name='staff_carousel_delete'),
    #
    # add these paths
    path('staff/orders/',                       views.order_list,          name='staff_order_list'),
    path('staff/orders/<int:pk>/',              views.order_detail,        name='staff_order_detail'),
    path('staff/orders/<int:pk>/status/',       views.order_status_update, name='staff_order_status'),
]