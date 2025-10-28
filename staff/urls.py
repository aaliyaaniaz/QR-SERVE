from django.urls import path
from .import views

urlpatterns = [
    path('', views.staff_dashboard, name="staff_dashboard"),
    path('login_staff/', views.login, name="login_staff"),  
    path('logout_staff/', views.logout, name="logout_staff"),
    path('add_food/', views.add_food, name='add_food'),
    path('serve_order_staff/', views.serve_order, name="serve_order_staff"),
    path('view_order_staff/<int:user_id>/<int:order_id>/', views.view_order, name="view_order_staff"),
    path('add_carousel/', views.add_carousel, name="add_carousel")
]