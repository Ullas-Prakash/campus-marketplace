from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'price', 'seller', 'department', 'contact', 'is_sold', 'created_at')
    list_filter = ('category', 'department', 'is_sold', 'created_at')
    search_fields = ('title', 'description', 'seller__username', 'contact')
    ordering = ('-created_at',)
