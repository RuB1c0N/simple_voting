from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required

# Create your views here.
def index(request):
    context = {
        'page_title': 'Simple Votings - Главная',
        'site_name': 'Simple Votings',
        'navigation': [
            {'title': 'Главная', 'url': '/'},
            {'title': 'Голосования', 'url': '/votings/'},
            {'title': 'Создать', 'url': '/create/'},
            {'title': 'О нас', 'url': '/about/'},
        ],
        'about_text': 'Платформа для создания и участия в простых голосованиях',
        'is_authenticated': request.user.is_authenticated,
        'show_auth_block': True,  # Показывать блок авторизации
    }
    return render(request, "index.html", context)
def login(request):
    """Страница авторизации и входа"""
    
    # Обработка формы входа
    if request.method == 'POST':
        # Определяем, какая форма была отправлена
        if 'login_submit' in request.POST:  # Форма входа
            form = AuthenticationForm(request, data=request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password')
                user = authenticate(username=username, password=password)
                if user is not None:
                    login(request, user)
                    messages.success(request, f'Добро пожаловать, {username}!')
                    return redirect('index')  # Перенаправление на главную
                else:
                    messages.error(request, 'Неверное имя пользователя или пароль')
            else:
                messages.error(request, 'Пожалуйста, исправьте ошибки в форме')
        
        elif 'register_submit' in request.POST:  # Форма регистрации
            # Здесь будет логика регистрации
            # Пока просто заглушка
            messages.info(request, 'Функция регистрации скоро будет доступна!')
    
    else:
        form = AuthenticationForm()
    
    context = {
        'page_title': 'Авторизация | Simple Votings',
        'form': form,
        'show_auth_block': False,  # Не показывать блок авторизации в шапке
        'current_page': 'login',
        'registration_fields': [
            {'name': 'username', 'label': 'Имя пользователя', 'type': 'text', 'required': True},
            {'name': 'email', 'label': 'Email', 'type': 'email', 'required': True},
            {'name': 'password1', 'label': 'Пароль', 'type': 'password', 'required': True},
            {'name': 'password2', 'label': 'Подтверждение пароля', 'type': 'password', 'required': True},
        ]
    }
    
    return render(request, 'login.html', context)
@login_required(login_url='/login/')
def votings(request):
    """Страница со списком голосований"""

    if request.method == 'POST' and 'create_voting' in request.POST:
        title = request.POST.get('voting_title', '').strip()
        content = request.POST.get('voting_content', '').strip()
        
        # Простая валидация
        errors = []
        if len(title) < 3:
            errors.append('Название должно быть не менее 3 символов')
        if len(content) < 10:
            errors.append('Описание должно быть не менее 10 символов')
        
        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            # ЗДЕСЬ В БУДУЩЕМ: сохранение в базу данных
            # new_voting = Voting(title=title, content=content)
            # new_voting.save()
            
            messages.success(request, f'Голосование "{title}" создано!')
            return redirect('votings')  # Редирект, чтобы очистить форму
    
    # Минимальный контекст - только для формы
    context = {
        'page_title': 'Создать голосование | Simple Votings',
        'is_authenticated': request.user.is_authenticated,
        'current_page': 'votings',
    }
    
    return render(request, 'votings.html', context)
@login_required(login_url='/login/')
def create(request):
    """Создание нового голосования"""
    context = {
        'page_title': 'Создать голосование',
        'max_options': 10,  # Максимальное количество вариантов ответа
        'min_options': 2,   # Минимальное количество
        'default_options': 3,  # Количество полей по умолчанию
    }
    
    # Обработка формы (упрощённо)
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        # Здесь будет логика сохранения в базу данных
        context['success_message'] = 'Голосование успешно создано!'
    
    return render(request, 'create.html', context)