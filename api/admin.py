from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db.models import Avg

from .models import Movie, Rating, User


class RatingInline(admin.TabularInline):
    model = Rating
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "genre", "release_date", "average_rating")
    list_filter = ("genre", "release_date")
    search_fields = ("title", "genre")
    inlines = (RatingInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            average_rating_value=Avg("movie_ratings__rating")
        )

    @admin.display(description="Average rating", ordering="average_rating_value")
    def average_rating(self, movie):
        if movie.average_rating_value is None:
            return "—"
        return f"{movie.average_rating_value:.1f}"


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("movie", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("movie__title", "user__username")
    readonly_fields = ("created_at",)


admin.site.register(User, UserAdmin)
