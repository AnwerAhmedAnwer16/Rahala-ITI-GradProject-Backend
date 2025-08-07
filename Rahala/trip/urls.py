from django.urls import path
from .views import TripCreateAPIView, TripListAPIView, TripDetailAPIView

urlpatterns = [
    path('create/', TripCreateAPIView.as_view(), name='trip-create'),
    path('', TripListAPIView.as_view(), name='trip-list'),  
    path('<int:id>/', TripDetailAPIView.as_view(), name='trip-detail'),  
]
