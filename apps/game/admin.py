from django.contrib import admin

from .models import GameSession


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "stage", "status", "winner", "created_at")
    list_filter = ("stage", "status", "winner")
    search_fields = ("id", "user__username")
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at", "updated_at", "completed_at")
