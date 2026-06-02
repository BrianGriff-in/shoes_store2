from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('products/', views.product_list_view, name='product_list'),
    path('products/<int:pk>/', views.product_detail_view, name='product_detail'),
    path('favourites/',      views.favourite_list_view, name='favourite_list'),
    path('favourites/add/',  views.favourite_add_view,  name='favourite_add'),
]