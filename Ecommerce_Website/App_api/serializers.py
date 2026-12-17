from rest_framework import serializers
from App.models import UserProduct


class UserProductSerializer(serializers.ModelSerializer):
    # seller_user is a ForeignKey to User (an integer ID by default).
    # StringRelatedField swaps that ID for the User's __str__ (i.e. username)
    # in the JSON output -- read-only, so it has no effect on POST/create.
    seller_username = serializers.StringRelatedField(source="seller_user", read_only=True)

    class Meta:
        model = UserProduct
        fields = (
            "id",
            "seller_username",
            "seller_name",
            "country_code",
            "mobile",
            "category",
            "price",
            "condition",
            "description",
            "original_image",
            "detected_image",
            "detection_status",
            "uploaded_at",
        )
        # detection_status and detected_image are set by the detection
        # pipeline (App/views.py -> detection()), not by the client that
        # creates the listing -- so they're readable in the response but
        # cannot be set/overwritten via a POST/PUT to this serializer.
        read_only_fields = ("detection_status", "detected_image", "uploaded_at")
