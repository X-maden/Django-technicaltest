from rest_framework import serializers
from .models import Task, Product, House, Foundation

class ProductSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("id", "reference", "weight_kg", "category", "manufacturing_date")

class HouseSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = House
        fields = ("id", "energy_rating", "nb_rooms", "has_garden")

class FoundationSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Foundation
        fields = ("id", "depth_cm", "material", "is_certified")

class TaskListSerializer(serializers.ModelSerializer):
    product = ProductSummarySerializer(read_only=True)
    house = HouseSummarySerializer(read_only=True)
    foundation = FoundationSummarySerializer(read_only=True)
    type = serializers.CharField(source='get_type_display', read_only=True)
    key_date = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ("id", "type", "created_at", "key_date", "product", "house", "foundation")

    def get_key_date(self, obj):
        return obj.key_date
