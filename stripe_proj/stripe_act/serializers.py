from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ['id', 'name', 'description', 'price']
        read_only_fields = ['id']


class StripeSessionSerializer(serializers.Serializer):
    session_id = serializers.CharField(read_only=True, help_text='ID сессии Stripe Checkout')