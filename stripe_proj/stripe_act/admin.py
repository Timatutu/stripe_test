from django.contrib import admin
from .models import Item, Order, Discount, Tax


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'description')
    list_display_links = ('name',)
    search_fields = ('name', 'description')
    list_filter = ('price',)


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'percent_off')
    list_display_links = ('name',)
    search_fields = ('name',)
    list_filter = ('percent_off',)


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'percentage', 'inclusive')
    list_display_links = ('name',)
    search_fields = ('name',)
    list_filter = ('percentage', 'inclusive')


class OrderItemInline(admin.TabularInline):
    model = Order.items.through
    extra = 1
    verbose_name = 'Товар'
    verbose_name_plural = 'Товары'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'get_items_count', 'get_total_price', 'discount', 'tax')
    list_display_links = ('id',)
    list_filter = ('created_at', 'discount', 'tax')
    readonly_fields = ('created_at', 'get_total_price', 'get_total_with_discount', 'get_total_with_tax')
    filter_horizontal = ('items',)
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('items', 'discount', 'tax', 'created_at')
        }),
        ('Стоимость', {
            'fields': ('get_total_price', 'get_total_with_discount', 'get_total_with_tax'),
            'classes': ('collapse',)
        }),
    )
    
    def get_items_count(self, obj):
        return obj.items.count()
    get_items_count.short_description = 'Количество товаров'
    
    def get_total_price(self, obj):
        return f"{obj.get_total_price()} ₽"
    get_total_price.short_description = 'Сумма товаров'
    
    def get_total_with_discount(self, obj):
        return f"{obj.get_total_with_discount()} ₽"
    get_total_with_discount.short_description = 'С учетом скидки'
    
    def get_total_with_tax(self, obj):
        return f"{obj.get_total_with_tax()} ₽"
    get_total_with_tax.short_description = 'Итоговая сумма'
