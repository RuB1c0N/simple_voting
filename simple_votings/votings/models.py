from django.db import models
# Create your models here.
class Users(models.Model):
    name = models.CharField(max_length=40)
    password = models.CharField()
    email = models.EmailField()

class Votings(models.Model):
    title = models.CharField(max_length=40)
    description = models.CharField(max_length=150)
    created_at = models.DateTimeField()
    author = models.ForeignKey(to=Users, on_delete=models.SET_NULL, null=True)

class Comments(models.Model):
    content = models.CharField()
    created_at = models.DateTimeField()
    voting = models.ForeignKey(to=Votings, on_delete=models.SET_NULL, null=True)
    author = models.ForeignKey(to=Users, on_delete=models.SET_NULL, null=True)

class Voting_Option(models.Model):
    option = models.CharField()
    voting = models.ForeignKey(to=Votings, on_delete=models.SET_NULL, null=True)
