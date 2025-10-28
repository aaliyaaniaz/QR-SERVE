from django.utils.html import format_html
from django.contrib import admin
from .models import *


# Register your models here.
@admin.register(User)
class User(admin.ModelAdmin):
    # readonly_fields = ('id',)
    list_display = ('id', 'name', 'phone')

    def get_list_display_links(self, request, list_display):
        return list_display
    
@admin.register(Food)
class Food(admin.ModelAdmin):
    list_display = ('image', 'id', 'title')

    def get_list_display_links(self, request, list_display):
        return list_display
    
    def image(self, obj):
        if obj.img:
            return format_html('<img src="{}" style="width: 50px; height: 50px; border-radius: 12%;" />', obj.img.url)
        return "No Image"
    image.short_description = 'Img'

@admin.register(Portion)
class Portion(admin.ModelAdmin):
    list_display = ('id', 'food', 'name', 'price')

    def get_list_display_links(self, request, list_display):
        return list_display
    
@admin.register(Cart)
class Cart(admin.ModelAdmin):
    def name(self, obj):
        return obj.user.name  
    name.short_description = 'User'
    list_display = ('id', 'name', 'portion_names')

    def get_list_display_links(self, request, list_display):
        return list_display

@admin.register(CartItem)
class CartItem(admin.ModelAdmin):
    list_display = ('id', 'cart', 'portion', 'quantity')

    def get_list_display_links(self, request, list_display):
        return list_display
    
@admin.register(Order)
class Order(admin.ModelAdmin):
    list_display = ('id', 'user', 'is_served', 'created_at')

    def get_list_display_links(self, request, list_display):
        return list_display
    
@admin.register(OrderItem)
class OrderItem(admin.ModelAdmin):
    list_display = ('id', 'order', 'portion', 'quantity')

    def get_list_display_links(self, request, list_display):
        return list_display
    
@admin.register(Carousel)
class Carousel(admin.ModelAdmin):
    list_display = ('image', 'id', 'name')

    def get_list_display_links(self, request, list_display):
        return list_display
    
    def image(self, obj):
        if obj.img:
            return format_html('<img src="{}" style="width: 50px; height: 50px; border-radius: 12%;" />', obj.img.url)
        return "No Image"
    image.short_description = 'Image'


admin.site.register(Review)