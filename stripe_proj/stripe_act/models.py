from django.db import models
from decimal import Decimal


class Item(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    
    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
    
    def __str__(self):
        return self.name


class Discount(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название скидки')
    percent_off = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        verbose_name='Процент скидки',
        help_text='Процент скидки (например, 10.00 для 10%)'
    )
    
    class Meta:
        verbose_name = 'Скидка'
        verbose_name_plural = 'Скидки'
    
    def __str__(self):
        return f"{self.name} ({self.percent_off}%)"


class Tax(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название налога')
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Процент налога',
        help_text='Процент налога (например, 20.00 для 20%)'
    )
    inclusive = models.BooleanField(
        default=False,
        verbose_name='Включен в цену',
        help_text='Если True, налог включен в цену товара'
    )
    
    class Meta:
        verbose_name = 'Налог'
        verbose_name_plural = 'Налоги'
    
    def __str__(self):
        return f"{self.name} ({self.percentage}%)"


class Order(models.Model):
    items = models.ManyToManyField(Item, verbose_name='Товары')
    discount = models.ForeignKey(
        Discount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Скидка',
        related_name='orders'
    )
    tax = models.ForeignKey(
        Tax,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Налог',
        related_name='orders'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id}"
    
    def get_total_price(self):
        total = sum(item.price for item in self.items.all())
        return total
    
    def get_total_with_discount(self):
        total = self.get_total_price()
        if self.discount:
            discount_amount = total * (self.discount.percent_off / Decimal('100'))
            total = total - discount_amount
        return total
    
    def get_total_with_tax(self):
        total = self.get_total_with_discount()
        if self.tax:
            if self.tax.inclusive:
                pass
            else:
                tax_amount = total * (self.tax.percentage / Decimal('100'))
                total = total + tax_amount
        return total