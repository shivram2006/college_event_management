from django.contrib import admin
from .models import Event, Category, Registration, Bookmark, Comment

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'color']

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'organizer', 'date', 'status', 'is_featured', 'is_important', 'views']
    list_filter = ['status', 'category', 'is_featured', 'is_important']
    search_fields = ['title', 'description']

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['student', 'event', 'status', 'created_at']

admin.site.register(Bookmark)
admin.site.register(Comment)
