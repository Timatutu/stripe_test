from django.conf import settings


def get_stripe_publishable_key():
    return settings.STRIPE_PUBLISHABLE_KEY

