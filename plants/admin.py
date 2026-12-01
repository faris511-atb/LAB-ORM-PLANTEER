from django.contrib import admin

from plants.models import Comment, Country, Plant


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_edible", "created_at")
    list_filter = ("category", "is_edible", "countries")
    search_fields = ("name", "about", "used_for")
    filter_horizontal = ("countries",)      # an easy box to choose the countries


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "plant", "created_at")
    search_fields = ("full_name", "content")
