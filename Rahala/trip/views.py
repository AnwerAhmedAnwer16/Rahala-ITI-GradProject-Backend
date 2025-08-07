# trip/views.py

from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.permissons import IsVerifiedUser, IsOwner
from .models import Trip, TripImage, TripVideo, TripTag
from .serializers import TripSerializer, TripImageSerializer, TripVideoSerializer, TripTagSerializer
from django.shortcuts import get_object_or_404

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

class TripDeleteAPIView(generics.DestroyAPIView):
    queryset = Trip.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    lookup_field = 'id'

class TripImageUploadAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def post(self, request, trip_id):
        trip = get_object_or_404(Trip, id=trip_id)

        # Check ownership
        self.check_object_permissions(request, trip)

        images = request.FILES.getlist('images')
        if not images:
            return Response({'detail': 'No images uploaded.'}, status=status.HTTP_400_BAD_REQUEST)

        uploaded = []
        for image in images:
            trip_image = TripImage.objects.create(trip=trip, image=image)
            uploaded.append(TripImageSerializer(trip_image).data)

        return Response(uploaded, status=status.HTTP_201_CREATED)
    
class TripVideoUploadAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def post(self, request, trip_id):
        trip = get_object_or_404(Trip, id=trip_id)
        self.check_object_permissions(request, trip)

        videos = request.FILES.getlist('videos')
        if not videos:
            return Response({'detail': 'No videos uploaded.'}, status=status.HTTP_400_BAD_REQUEST)

        uploaded = []
        for video in videos:
            trip_video = TripVideo.objects.create(trip=trip, video=video)
            uploaded.append(TripVideoSerializer(trip_video).data)

        return Response(uploaded, status=status.HTTP_201_CREATED)
    
class TripImageDeleteAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, image_id):
        image = get_object_or_404(TripImage, id=image_id)

        if image.trip.user != request.user:
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        image.delete()
        return Response({'detail': 'Image deleted.'}, status=status.HTTP_204_NO_CONTENT)

class TripVideoDeleteAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, video_id):
        video = get_object_or_404(TripVideo, id=video_id)

        if video.trip.user != request.user:
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        video.delete()
        return Response({'detail': 'Video deleted.'}, status=status.HTTP_204_NO_CONTENT)

class TripTagAddAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def post(self, request, trip_id):
        trip = get_object_or_404(Trip, id=trip_id)
        self.check_object_permissions(request, trip)

        tag_names = request.data.get('tags', [])
        if not isinstance(tag_names, list) or not tag_names:
            return Response({'detail': 'Provide a non-empty list of tag names.'}, status=400)

        added = []
        for name in tag_names:
            tag, _ = TripTag.objects.get_or_create(name=name)
            trip.tags.add(tag)
            added.append({'id': tag.id, 'name': tag.name})

        return Response(added, status=201)

class TripTagRemoveAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def delete(self, request, trip_id, tag_id):
        trip = get_object_or_404(Trip, id=trip_id)
        self.check_object_permissions(request, trip)

        tag = get_object_or_404(TripTag, id=tag_id)
        trip.tags.remove(tag)

        return Response({'detail': f'Tag "{tag.name}" removed.'}, status=204)

class TripTagListForTripAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, id=trip_id)
        tags = trip.tags.all()
        serializer = TripTagSerializer(tags, many=True)
        return Response(serializer.data)

