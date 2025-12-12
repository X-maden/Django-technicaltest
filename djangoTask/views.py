from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Task
from .serializers import TaskListSerializer

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = 'page_size'
    max_page_size = 100

class TaskViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TaskListSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = {
        'type': ['exact'],
        'product__reference': ['exact'],
        'house': ['exact'],
        'foundation': ['exact'],
    }
    ordering_fields = ['created_at', 'scheduled_date', 'planned_shipping_date']

    def get_queryset(self):
        qs = Task.objects.all().select_related('product', 'house', 'foundation')
        return qs

