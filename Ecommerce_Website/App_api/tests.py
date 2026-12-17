from django.contrib.auth.models import User
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase
from rest_framework import status
from App.models import UserProduct


class ProductListTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="seller1", password="testpass123")
        image = SimpleUploadedFile("test.jpg", b"filecontent", content_type="image/jpeg")
        UserProduct.objects.create(
            seller_user=self.user,
            seller_name="seller1",
            mobile="9999999999",
            category="Smartphones",
            price=5000,
            condition="Used",
            original_image=image,
        )

    def test_list_products(self):
        url = reverse("App_api:product-list")
        response = self.client.get(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create_product_requires_login(self):
        url = reverse("App_api:product-list")
        response = self.client.post(url, {}, format="json")
        # IsAuthenticatedOrReadOnly should block anonymous POST
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
