from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
def login(request):
    context = {}
    return render(request, "login.html", context)
    return HttpResponse("Регистрация")
def index(request):
    context = {}
    return render(request, "index.html", context)
    return HttpResponse("Выбор опроса")
def votings(request):
    context = {}
    return render(request, "votings.html", context)
    return HttpResponse("Голосование")