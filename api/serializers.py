from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth import authenticate
from django.db.models import Avg
from rest_framework import serializers

from .models import User, Movie, Rating


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        username = data.get("username")
        password = data.get("password")
        user = authenticate(username=username, password=password)
        if user and user.is_active:
            data["user"] = user
        else:
            raise serializers.ValidationError("Invalid credentials")
        return data


class MovieSerializer(serializers.ModelSerializer):
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Movie
        fields = ["id", "title", "genre", "average_rating", "release_date"]

    def get_average_rating(self, movie):
        if hasattr(movie, "average_rating_value"):
            average = movie.average_rating_value
        else:
            average = movie.movie_ratings.aggregate(average=Avg("rating"))["average"]
        if average is None:
            return None
        return str(average.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = ["id", "rating", "created_at"]
        read_only_fields = ["id", "created_at"]
