from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Voting(models.Model):
    """Модель для голосования"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    multiple_choice = models.BooleanField(default=False, help_text="Разрешить выбор нескольких вариантов")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_votings')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def vote_count(self):
        """Общее количество голосов"""
        return self.votes.count()


class VotingOption(models.Model):
    """Вариант ответа в голосовании"""
    voting = models.ForeignKey(Voting, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.option_text

    def vote_count(self):
        """Количество голосов за этот вариант"""
        return self.votes.count()


class Vote(models.Model):
    """Голос пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='votes')
    voting = models.ForeignKey(Voting, on_delete=models.CASCADE, related_name='votes')
    option = models.ForeignKey(VotingOption, on_delete=models.CASCADE, related_name='votes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'voting', 'option')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} -> {self.option}"


class Comment(models.Model):
    """Комментарий к голосованию"""
    voting = models.ForeignKey(Voting, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Комментарий от {self.author} к '{self.voting}'"
