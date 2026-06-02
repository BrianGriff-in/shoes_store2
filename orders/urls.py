from django.urls import path
from . import views

urlpatterns = [
    path('checkout/',                  views.checkout_view,      name='checkout'),
    path('orders/',                    views.order_list_view,    name='order_list'),
    path('orders/<int:pk>/',           views.order_detail_view,  name='order_detail'),
    path('orders/<int:pk>/payment/',   views.order_payment_view, name='order_payment'),
    path('orders/<int:pk>/cancel/',    views.order_cancel_view,  name='order_cancel'),
]