from django.contrib import admin
from .models import Voting, VotingOption, Vote, Comment


@admin.register(Voting)
class VotingAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'is_active', 'vote_count')
    list_filter = ('created_at', 'is_active', 'multiple_choice')
    search_fields = ('title', 'description', 'author__username')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'author', 'multiple_choice')
        }),
        ('Статус', {
            'fields': ('is_active',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VotingOption)
class VotingOptionAdmin(admin.ModelAdmin):
    list_display = ('option_text', 'voting', 'vote_count')
    list_filter = ('voting',)
    search_fields = ('option_text', 'voting__title')
    raw_id_fields = ('voting',)


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'voting', 'option', 'created_at')
    list_filter = ('created_at', 'voting')
    search_fields = ('user__username', 'voting__title', 'option__option_text')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user', 'voting', 'option')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'voting', 'created_at')
    list_filter = ('created_at', 'voting')
    search_fields = ('author__username', 'voting__title', 'content')
    readonly_fields = ('created_at',)
    raw_id_fields = ('voting', 'author')
