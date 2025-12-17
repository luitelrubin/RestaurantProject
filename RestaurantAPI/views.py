from RestaurantAPI import serializers
from RestaurantAPI import models
from RestaurantAPI.permissions import IsManager

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import viewsets

from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User, Group


class CategoriesView(generics.ListCreateAPIView):
    queryset = models.Category.objects.all()
    serializer_class = serializers.CategorySerializer

    def get_permissions(self):
        permission_classes = []
        if self.request.method != "GET":
            permission_classes = [IsManager | IsAdminUser]
        return [permission() for permission in permission_classes]


class MenuItemsView(generics.ListCreateAPIView):
    queryset = models.MenuItem.objects.all()
    serializer_class = serializers.MenuItemSerializer
    search_fields = ["category__title"]
    ordering_fields = ["price"]

    def get_permissions(self):
        permission_classes = []
        if self.request.method != "GET":
            permission_classes = [IsManager | IsAdminUser]
        return [permission() for permission in permission_classes]


class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.MenuItem.objects.all()
    serializer_class = serializers.MenuItemSerializer

    def get_permissions(self):
        permission_classes = []
        if self.request.method != "GET":
            permission_classes = [IsManager | IsAdminUser]
        return [permission() for permission in permission_classes]


class CartView(generics.ListCreateAPIView):
    queryset = models.Cart.objects.all()
    serializer_class = serializers.CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return models.Cart.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        models.Cart.objects.filter(user=self.request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class OrderView(generics.ListCreateAPIView):
    queryset = models.Order.objects.all()
    serializer_class = serializers.OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser or user.groups.filter(name="Manager").exists():
            return models.Order.objects.all()
        elif user.groups.filter(name="Delivery crew").exists():
            return models.Order.objects.filter(delivery_crew=user)
        else:
            return models.Order.objects.filter(user=user)

    def create(self, request, *args, **kwargs):
        menuitem_count = models.Cart.objects.filter(user=self.request.user).count()
        if menuitem_count == 0:
            return Response({"message": "Nothing in cart"})

        data = request.data.copy()
        total = self.get_total_price(self.request.user)
        data["total"] = total
        data["user"] = self.request.user.id
        order_serializer = serializers.OrderSerializer(data=data)
        if order_serializer.is_valid():
            order = order_serializer.save()

            items = models.Cart.objects.filter(user=self.request.user)

            for item in items.values():
                orderitem = models.OrderItem(
                    order=order,
                    menuitem_id=item["menuitem_id"],
                    price=item["price"],
                    quantity=item["quantity"],
                )
                orderitem.save()
            models.Cart.objects.filter(user=self.request.user).delete()

            result = order_serializer.data.copy()
            result["total"] = total
            return Response(result)

    def get_total_price(self, user):
        result = models.Cart.objects.filter(user=user).aggregate(total=Sum("price"))
        return result["total"] or 0


class SingleOrderView(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Order.objects.all()
    serializer_class = serializers.OrderSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        if self.request.user.groups.count() == 0:
            return Response(
                {"message": "You don't have permission to perform this action"},
                status=status.HTTP_403_FORBIDDEN,
            )
        else:
            return super().update(request, *args, **kwargs)


class ManagerViewSet(viewsets.ViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = serializers.UserSerializer

    def create(self, request):
        user = get_object_or_404(User, username=request.data.get("username"))
        managers = Group.objects.get(name="Manager")
        managers.user_set.add(user)
        return Response(
            {"message": "User added to Manager group"}, status=status.HTTP_200_OK
        )

    def list(self, request):
        managers = User.objects.filter(groups__name="Manager")
        items = serializers.UserSerializer(managers, many=True)
        return Response(items.data, status=status.HTTP_200_OK)

    def destroy(self, request):
        user = get_object_or_404(User, username=request.data.get("username"))
        manager = Group.objects.get(name="Manager")
        manager.user_set.remove(user)
        return Response(
            {"message": "User removed from Manager group"}, status=status.HTTP_200_OK
        )


class DeliveryCrewViewSet(viewsets.ViewSet):
    permission_classes = [IsAdminUser | IsManager]
    serializer_class = serializers.UserSerializer

    def create(self, request):
        user = get_object_or_404(User, username=request.data.get("username"))
        delivery_crew = Group.objects.get(name="Delivery crew")
        delivery_crew.user_set.add(user)
        return Response({"message": "User added to Delivery crew successfully"})

    def list(self, request):
        users = User.objects.filter(groups__name="Delivery crew")
        item = serializers.UserSerializer(users, many=True)
        return Response(item.data)

    def destroy(self, request):
        user = get_object_or_404(User, username=request.data.get("username"))
        delivery_crew = Group.objects.get(name="Delivery crew")
        delivery_crew.user_set.remove(user)
        return Response(
            {"message": "User removed from Delivery crew group"},
            status=status.HTTP_200_OK,
        )
