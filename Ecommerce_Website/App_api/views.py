from rest_framework import generics, permissions
from App.models import UserProduct
from .serializers import UserProductSerializer


class ProductList(generics.ListCreateAPIView):
    """
    GET  /api/products/   -> list every product
    POST /api/products/   -> create a new product (must be logged in)
    """
    queryset = UserProduct.objects.all()
    serializer_class = UserProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        # seller_user isn't in the serializer's `fields`, so the client
        # never sends it -- we attach the logged-in user ourselves here,
        # same way App/views.py's selling() does with request.user.
        serializer.save(
            seller_user=self.request.user,
            seller_name=self.request.user.username,
        )


class ProductDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/products/<id>/  -> single product
    PUT    /api/products/<id>/  -> full update
    PATCH  /api/products/<id>/  -> partial update
    DELETE /api/products/<id>/  -> delete
    """
    queryset = UserProduct.objects.all()
    serializer_class = UserProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
