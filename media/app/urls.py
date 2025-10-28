from django.urls import path
from .import views

urlpatterns = [
    path('', views.home, name='home'),
    path('review/', views.review, name="review"),
    path('about/', views.about, name="about"),
    path('foods/', views.foods, name="foods"),
    path('login/', views.login, name='login'),
    path('register/', views.register, name="reg"),
    path('logout/', views.logout, name="logout"),
    path('cart/', views.cart, name='cart'),
    path('add_cart/', views.add_cart, name='add_cart'),
    path("submit_cart/", views.submit_cart, name="submit_cart"),
    path('delete_cart/', views.delete_cart, name='delete_cart'),
    path("orders/<int:order_id>/", views.order_details, name="order_details"),
    path("orders/serve/", views.serve_order, name="serve_order"),
    path("order_list/", views.order_list, name="order_list"),
    path('verify_order/', views.verify_order, name='verify_order'),
]