from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
def login(request):
    return HttpResponse("Регистрация")
def index(request):
    return HttpResponse("Выбор опроса")
def votings(request):
    return HttpResponse("Голосование")