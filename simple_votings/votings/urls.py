
from django.urls import path
from . import views

urlpatterns = [
    path('', views.login, name="login"),
    path('choose/', views.index, name="index"),
    path('vote/', views.votings, name="votings"),
]