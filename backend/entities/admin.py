from django.contrib import admin
from .models import Category, Entity, Comment, VotePair, EloMatch


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Entity)
class EntityAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "elo_rating")
    list_filter = ("category",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "entity", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")


@admin.register(VotePair)
class VotePairAdmin(admin.ModelAdmin):
    list_display = ("id", "category", "left_entity", "right_entity", "created_at")
    list_filter = ("category",)


@admin.register(EloMatch)
class EloMatchAdmin(admin.ModelAdmin):
    list_display = ("id", "category", "winner", "loser", "created_at")
    list_filter = ("category", "created_at")

# Register your models here.
