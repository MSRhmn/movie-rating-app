from rest_framework.authtoken.models import Token
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from django.db.models import Avg
from django.shortcuts import get_object_or_404

from .models import User, Movie, Rating
from .serializers import (
    UserSerializer,
    MovieSerializer,
    RatingSerializer,
    LoginSerializer,
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.validated_data["user"]
            token, created = Token.objects.get_or_create(user=user)
            return Response(
                {"token": token.key, "message": "Login Successful"},
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MovieListView(generics.ListCreateAPIView):
    queryset = Movie.objects.annotate(
        average_rating_value=Avg("movie_ratings__rating")
    )
    serializer_class = MovieSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        if not self.request.user.is_staff:
            raise PermissionDenied("You do not have permission to add movies.")
        serializer.save()


class MovieDetailView(generics.RetrieveAPIView):
    queryset = Movie.objects.annotate(
        average_rating_value=Avg("movie_ratings__rating")
    )
    serializer_class = MovieSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class RateMovieView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, movie_id):
        movie = get_object_or_404(Movie, id=movie_id)
        serializer = RatingSerializer(data=request.data)
        if serializer.is_valid():
            rating, created = Rating.objects.update_or_create(
                user=request.user,
                movie=movie,
                defaults={"rating": serializer.validated_data["rating"]},
            )
            return Response(
                {
                    "id": rating.id,
                    "rating": str(rating.rating),
                    "message": (
                        "Movie rating submitted"
                        if created
                        else "Movie rating updated"
                    ),
                },
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
