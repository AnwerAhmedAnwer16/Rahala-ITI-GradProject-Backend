# trip/views.py

from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.permissons import IsVerifiedUser, IsOwner

from .models import Trip, TripImage, TripVideo, TripTag
from .serializers import TripSerializer

class TripCreateAPIView(generics.CreateAPIView):
    serializer_class = TripSerializer
    permission_classes = [IsAuthenticated, IsVerifiedUser]

    def post(self, request, *args, **kwargs):
        user = request.user
        caption = request.data.get('caption')
        location = request.data.get('location')

        images = request.FILES.getlist('images')
        videos = request.FILES.getlist('videos')
        tags = request.data.getlist('tags')  # Assuming tag names

        if not images and not videos:
            return Response({'detail': 'You must upload at least one image or one video.'},
                            status=status.HTTP_400_BAD_REQUEST)

        trip = Trip.objects.create(user=user, caption=caption, location=location)

        for image in images:
            TripImage.objects.create(trip=trip, image=image)

        for video in videos:
            TripVideo.objects.create(trip=trip, video=video)

        for tag_name in tags:
            tag, _ = TripTag.objects.get_or_create(name=tag_name)
            trip.tags.add(tag)

        serializer = self.get_serializer(trip)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class TripListAPIView(generics.ListAPIView):
    queryset = Trip.objects.all().order_by('-created_at')
    serializer_class = TripSerializer

class TripDetailAPIView(generics.RetrieveAPIView):
    queryset = Trip.objects.all()
    serializer_class = TripSerializer
    lookup_field = 'id'


class TripUpdateAPIView(generics.UpdateAPIView):
    queryset = Trip.objects.all()
    serializer_class = TripSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    lookup_field = 'id'

    def perform_update(self, serializer):
        serializer.save()
