from django.shortcuts import render

# Create your views here.
def login(request):
    context = {}
    return render(request, "login.html", context)
def index(request):
    context = {}
    return render(request, "index.html", context)
def votings(request):
    context = {}
    return render(request, "votings.html", context)