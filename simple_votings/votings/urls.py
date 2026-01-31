from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path('votings/', views.votings, name="votings"),
    path('votings/<int:voting_id>/', views.voting_detail, name="voting_detail"),
    path('create/', views.create, name="create"),
    path('my-votings/', views.my_votings, name="my_votings"),
    path('votings/<int:voting_id>/comment/', views.add_comment, name="add_comment"),
]