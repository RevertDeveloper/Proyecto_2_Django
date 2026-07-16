from django.contrib import admin

from .models import Category, Product, StockMovement, Supplier


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    ordering = ('name',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_name', 'email', 'phone', 'created_at')
    search_fields = ('name', 'contact_name', 'email', 'phone')
    ordering = ('name',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'sku',
        'category',
        'supplier',
        'current_stock',
        'minimum_stock',
        'unit_price',
        'is_active',
        'low_stock_status',
    )
    list_filter = ('category', 'supplier', 'is_active')
    search_fields = ('name', 'sku', 'description')
    ordering = ('name',)
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(boolean=True, description='stock bajo')
    def low_stock_status(self, obj):
        return obj.is_low_stock


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('product', 'movement_type', 'quantity', 'created_at')
    list_filter = ('movement_type', 'created_at', 'product')
    search_fields = ('product__name', 'product__sku', 'notes')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

    def has_change_permission(self, request, obj=None):
        if obj is not None:
            return False
        return super().has_change_permission(request, obj)

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop('delete_selected', None)
        return actions
