from django.urls import path
from . import views

app_name = 'stripe_act'

urlpatterns = [
    path('', views.index, name='index'),
    path('item/<int:id>/', views.get_item, name='item'),
    path('buy/<int:id>/', views.buy_item, name='buy'),
    path('order/create/', views.create_order, name='create_order'),
    path('order/<int:id>/', views.get_order, name='order'),
    path('order/<int:id>/buy/', views.buy_order, name='buy_order'),
]

