from django.core.management.base import BaseCommand
from stripe_proj.stripe_act.models import Item, Discount, Tax


class Command(BaseCommand):
    help = 'Создает тестовые данные: товары, скидки и налоги'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')
        
        items_data = [
            {'name': 'Ноутбук', 'description': 'Мощный ноутбук для работы и игр', 'price': 75000.00},
            {'name': 'Смартфон', 'description': 'Современный смартфон с отличной камерой', 'price': 35000.00},
            {'name': 'Наушники', 'description': 'Беспроводные наушники с шумоподавлением', 'price': 12000.00},
            {'name': 'Планшет', 'description': 'Планшет для работы и развлечений', 'price': 25000.00},
            {'name': 'Клавиатура', 'description': 'Механическая клавиатура для геймеров', 'price': 5000.00},
            {'name': 'Мышь', 'description': 'Игровая мышь с RGB подсветкой', 'price': 3000.00},
            {'name': 'Монитор', 'description': '4K монитор 27 дюймов', 'price': 30000.00},
            {'name': 'Веб-камера', 'description': 'Full HD веб-камера для видеозвонков', 'price': 8000.00},
        ]
        
        discounts_data = [
            {'name': 'Скидка 10%', 'percent_off': 10.00},
            {'name': 'Скидка 15%', 'percent_off': 15.00},
            {'name': 'Скидка 20%', 'percent_off': 20.00},
            {'name': 'Скидка 25%', 'percent_off': 25.00},
            {'name': 'Скидка 50%', 'percent_off': 50.00},
        ]
        
        taxes_data = [
            {'name': 'НДС 20%', 'percentage': 20.00, 'inclusive': False},
            {'name': 'НДС 20% (включен)', 'percentage': 20.00, 'inclusive': True},
            {'name': 'Налог 10%', 'percentage': 10.00, 'inclusive': False},
        ]
        
        created_items = []
        for item_data in items_data:
            item, created = Item.objects.get_or_create(
                name=item_data['name'],
                defaults={
                    'description': item_data['description'],
                    'price': item_data['price']
                }
            )
            if created:
                created_items.append(item)
                self.stdout.write(self.style.SUCCESS(f'[OK] Created item: {item.name} - {item.price} RUB'))
            else:
                self.stdout.write(self.style.WARNING(f'[SKIP] Item already exists: {item.name}'))
        
        for discount_data in discounts_data:
            discount, created = Discount.objects.get_or_create(
                name=discount_data['name'],
                defaults={'percent_off': discount_data['percent_off']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'[OK] Created discount: {discount.name} ({discount.percent_off}%)'))
            else:
                self.stdout.write(self.style.WARNING(f'[SKIP] Discount already exists: {discount.name}'))
        
        for tax_data in taxes_data:
            tax, created = Tax.objects.get_or_create(
                name=tax_data['name'],
                defaults={
                    'percentage': tax_data['percentage'],
                    'inclusive': tax_data['inclusive']
                }
            )
            if created:
                inclusive_text = ' (inclusive)' if tax.inclusive else ''
                self.stdout.write(self.style.SUCCESS(f'[OK] Created tax: {tax.name} ({tax.percentage}%){inclusive_text}'))
            else:
                self.stdout.write(self.style.WARNING(f'[SKIP] Tax already exists: {tax.name}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n[SUCCESS] Created {len(created_items)} items'))
        self.stdout.write(self.style.SUCCESS('Test data is ready!'))

