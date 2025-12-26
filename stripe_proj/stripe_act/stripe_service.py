from django.conf import settings
import stripe
from decimal import Decimal

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_checkout_session(item, success_url, cancel_url):
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'rub',
                    'product_data': {
                        'name': item.name,
                        'description': item.description,
                    },
                    'unit_amount': int(item.price * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=success_url,
            cancel_url=cancel_url,
        )
        return session
    except stripe.error.StripeError as e:
        raise e


def create_order_checkout_session(order, success_url, cancel_url):
    try:
        line_items = []
        for item in order.items.all():
            line_items.append({
                'price_data': {
                    'currency': 'rub',
                    'product_data': {
                        'name': item.name,
                        'description': item.description,
                    },
                    'unit_amount': int(item.price * 100),
                },
                'quantity': 1,
            })
        
        session_params = {
            'payment_method_types': ['card'],
            'line_items': line_items,
            'mode': 'payment',
            'success_url': success_url,
            'cancel_url': cancel_url,
        }
        
        if order.discount:
            coupon_id = f"discount_{order.discount.id}"
            try:
                coupon = stripe.Coupon.retrieve(coupon_id)
            except stripe.error.InvalidRequestError:
                coupon = stripe.Coupon.create(
                    percent_off=float(order.discount.percent_off),
                    duration='once',
                    name=order.discount.name,
                )
                coupon_id = coupon.id
            session_params['discounts'] = [{'coupon': coupon_id}]
        
        if order.tax:
            tax_rate_id = f"tax_{order.tax.id}"
            try:
                tax_rate = stripe.TaxRate.retrieve(tax_rate_id)
            except stripe.error.InvalidRequestError:
                tax_rate = stripe.TaxRate.create(
                    display_name=order.tax.name,
                    percentage=float(order.tax.percentage),
                    inclusive=order.tax.inclusive,
                )
                tax_rate_id = tax_rate.id
            for line_item in line_items:
                line_item['tax_rates'] = [tax_rate_id]
        
        session = stripe.checkout.Session.create(**session_params)
        return session
        
    except stripe.error.StripeError as e:
        raise e
