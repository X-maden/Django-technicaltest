from rest_framework.routers import DefaultRouter
from djangoTask.views import TaskViewSet
router = DefaultRouter()
router.register(r'api/tasks', TaskViewSet, basename='tasks')
urlpatterns = router.urls
