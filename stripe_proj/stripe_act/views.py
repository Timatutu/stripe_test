from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.http import require_http_methods
from .models import Item, Order, Discount, Tax
from .stripe_service import create_checkout_session, create_order_checkout_session
from .stripe_client import get_stripe_publishable_key


def index(request):
    items = Item.objects.all()[:5]
    return render(request, 'stripe_act/index.html', {
        'items': items,
        'total_items': Item.objects.count(),
    })


def get_item(request, id):
    item = get_object_or_404(Item, id=id)
    
    context = {
        'item': item,
        'stripe_publishable_key': get_stripe_publishable_key(),
    }
    
    return render(request, 'stripe_act/item.html', context)


def buy_item(request, id):
    item = get_object_or_404(Item, id=id)
    
    try:
        base_url = request.build_absolute_uri('/')
        success_url = base_url + 'api/success/'
        cancel_url = base_url + f'api/item/{id}/'
        
        session = create_checkout_session(item, success_url, cancel_url)
        
        return JsonResponse({'session_id': session.id})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def create_order(request):
    if request.method == 'POST':
        item_ids = request.POST.getlist('items')
        discount_id = request.POST.get('discount', None)
        tax_id = request.POST.get('tax', None)
        
        if not item_ids:
            return render(request, 'stripe_act/create_order.html', {
                'items': Item.objects.all(),
                'discounts': Discount.objects.all(),
                'taxes': Tax.objects.all(),
                'error': 'Выберите хотя бы один товар',
            })
        
        order = Order.objects.create()
        order.items.set(Item.objects.filter(id__in=item_ids))
        
        if discount_id:
            order.discount = Discount.objects.get(id=discount_id)
        if tax_id:
            order.tax = Tax.objects.get(id=tax_id)
        order.save()
        
        return redirect('stripe_act:order', id=order.id)
    
    return render(request, 'stripe_act/create_order.html', {
        'items': Item.objects.all(),
        'discounts': Discount.objects.all(),
        'taxes': Tax.objects.all(),
        'stripe_publishable_key': get_stripe_publishable_key(),
    })


def get_order(request, id):
    order = get_object_or_404(Order, id=id)
    
    total_price = order.get_total_price()
    total_with_discount = order.get_total_with_discount()
    total_with_tax = order.get_total_with_tax()
    
    discount_amount = total_price - total_with_discount if order.discount else 0
    tax_amount = total_with_tax - total_with_discount if order.tax else 0
    
    context = {
        'order': order,
        'items': order.items.all(),
        'total_price': total_price,
        'total_with_discount': total_with_discount,
        'total_with_tax': total_with_tax,
        'discount_amount': discount_amount,
        'tax_amount': tax_amount,
        'stripe_publishable_key': get_stripe_publishable_key(),
    }
    
    return render(request, 'stripe_act/order.html', context)


def buy_order(request, id):
    order = get_object_or_404(Order, id=id)
    
    try:
        base_url = request.build_absolute_uri('/')
        success_url = base_url + 'api/success/'
        cancel_url = base_url + f'api/order/{id}/'
        
        session = create_order_checkout_session(order, success_url, cancel_url)
        
        return JsonResponse({'session_id': session.id})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
