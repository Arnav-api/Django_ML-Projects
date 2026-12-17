from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "App"

urlpatterns = [
    path("", views.home, name="home"),
    path("Contact/", views.Contact, name="contact"),
    path("response/", views.response, name="response"),
    path("image_processing/", views.image_processing, name="image_processing"),
    path("object_classification/", views.object_classification, name="object_classification"),
    path("ecommerce/", views.ecommerce, name="ecommerce"),
    path("categories/", views.categories, name="categories"),
    path("selling/", views.selling, name="selling"),
    path("sell/", views.selling, name="sell"),
    path("detection/", views.detection, name="detection"),
    path("all-products/", views.all_products, name="all_products"),
    path("product/<int:id>/", views.product_detail, name="product_detail"),
    path("add_to_cart/<int:id>/", views.add_to_cart, name="add_to_cart"),
    path("chat/<int:product_id>/", views.chat_view, name="chat"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="/"), name="logout"),
]
