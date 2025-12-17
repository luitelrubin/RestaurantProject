from rest_framework import serializers
from RestaurantAPI.models import MenuItem, Category, Cart, Order, OrderItem
from django.contrib.auth.models import User
from datetime import date
from decimal import Decimal


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "title", "slug"]


class MenuItemSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())

    class Meta:
        model = MenuItem
        fields = ["id", "title", "price", "featured", "category"]


class CartSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), default=serializers.CurrentUserDefault()
    )

    def validate(self, attrs):
        menuitem = attrs.get("menuitem")
        quantity = attrs.get("quantity")

        if menuitem:  # get unit price from menuitem's price field
            attrs["unit_price"] = menuitem.price

        unit_price = attrs.get("unit_price")
        if quantity is None or quantity <= 0:
            raise serializers.ValidationError("Quantity should be a positive integer")
        if unit_price is None or unit_price < 0:
            raise serializers.ValidationError(
                "Unit price should be a non-negative real number."
            )
        attrs["price"] = quantity * Decimal(unit_price)
        return attrs

    class Meta:
        model = Cart
        fields = ["id", "user", "menuitem", "quantity", "unit_price", "price"]
        read_only_fields = ["price", "unit_price"]


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "order", "menuitem", "quantity", "price"]


class OrderSerializer(serializers.ModelSerializer):
    orderitem = OrderItemSerializer(many=True, read_only=True, source="order")

    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "delivery_crew",
            "status",
            "total",
            "date",
            "orderitem",
        ]
        read_only_fields = ["date"]


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]
