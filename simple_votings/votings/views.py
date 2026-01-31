from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Voting, VotingOption, Vote, Comment


def index(request):
    """Главная страница"""
    votings = Voting.objects.filter(is_active=True).count()
    users = User.objects.count()
    context = {
        'page_title': 'Simple Votings - Главная',
        'site_name': 'Simple Votings',
        'navigation': [
            {'title': 'Главная', 'url': '/'},
            {'title': 'Голосования', 'url': '/votings/'},
            {'title': 'Создать', 'url': '/create/'},
        ],
        'about_text': 'Платформа для создания и участия в простых голосованиях',
        'is_authenticated': request.user.is_authenticated,
        'show_auth_block': True,
        'votings_count': votings,
        'users_count': users,
    }
    return render(request, "index.html", context)


def login_view(request):
    """Страница авторизации и регистрации"""
    
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        if 'login_submit' in request.POST:
            form = AuthenticationForm(request, data=request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password')
                user = authenticate(username=username, password=password)
                if user is not None:
                    login(request, user)
                    messages.success(request, f'Добро пожаловать, {username}!')
                    return redirect('index')
                else:
                    messages.error(request, 'Неверное имя пользователя или пароль')
            else:
                messages.error(request, 'Пожалуйста, исправьте ошибки в форме')
        
        elif 'register_submit' in request.POST:
            form = UserCreationForm(request.POST)
            if form.is_valid():
                user = form.save()
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.username}! Ваш аккаунт успешно создан.')
                return redirect('index')
            else:
                messages.error(request, 'Пожалуйста, исправьте ошибки при регистрации')
    else:
        form = AuthenticationForm()
    
    context = {
        'page_title': 'Авторизация | Simple Votings',
        'form': form,
        'show_auth_block': False,
        'current_page': 'login',
    }
    
    return render(request, 'login.html', context)


def logout_view(request):
    """Выход пользователя"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из аккаунта.')
    return redirect('index')


@login_required(login_url='/login/')
def votings(request):
    """Страница со списком голосований"""
    votings_list = Voting.objects.filter(is_active=True).prefetch_related('options')
    
    status_filter = request.GET.get('status', 'all')
    search = request.GET.get('search', '')
    
    if search:
        votings_list = votings_list.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )
    
    # Добавляем информацию о том, голосовал ли текущий пользователь
    for voting in votings_list:
        voting.user_voted = Vote.objects.filter(
            voting=voting, user=request.user
        ).exists()
    
    context = {
        'page_title': 'Все голосования',
        'votings': votings_list,
        'total_count': votings_list.count(),
        'search_query': search,
        'current_page': 'votings',
    }
    
    return render(request, 'votings.html', context)


@login_required(login_url='/login/')
def voting_detail(request, voting_id):
    """Подробная страница голосования"""
    voting = get_object_or_404(Voting, id=voting_id, is_active=True)
    
    user_vote = Vote.objects.filter(voting=voting, user=request.user)
    user_voted_options = list(user_vote.values_list('option_id', flat=True))
    
    if request.method == 'POST':
        if not voting.is_active:
            messages.error(request, 'Это голосование закрыто.')
            return redirect('voting_detail', voting_id=voting_id)
        
        option_ids = request.POST.getlist('option')
        
        if not option_ids:
            messages.error(request, 'Пожалуйста, выберите хотя бы один вариант.')
            return redirect('voting_detail', voting_id=voting_id)
        
        # Удаляем старые голоса пользователя за это голосование
        user_vote.delete()
        
        # Для однозначного выбора проверяем, что не выбрано более одного варианта
        if not voting.multiple_choice and len(option_ids) > 1:
            messages.error(request, 'Для этого голосования возможен только один выбор.')
            return redirect('voting_detail', voting_id=voting_id)
        
        # Проверяем, что все опции принадлежат этому голосованию
        options = VotingOption.objects.filter(voting=voting, id__in=option_ids)
        if options.count() != len(option_ids):
            messages.error(request, 'Некорректные варианты ответов.')
            return redirect('voting_detail', voting_id=voting_id)
        
        # Создаём голоса
        for option in options:
            Vote.objects.get_or_create(user=request.user, voting=voting, option=option)
        
        messages.success(request, 'Ваш голос учтён!')
        return redirect('voting_detail', voting_id=voting_id)
    
    # Подсчитываем голоса
    options_with_votes = []
    
    # Для множественного выбора - считаем уникальных пользователей
    # Для однозначного выбора - считаем все голоса
    if voting.multiple_choice:
        total_votes = Vote.objects.filter(voting=voting).values('user').distinct().count()
        
        for option in voting.options.all():
            # Количество уникальных пользователей, выбравших этот вариант
            vote_count = Vote.objects.filter(option=option, voting=voting).values('user').distinct().count()
            percentage = (vote_count / total_votes * 100) if total_votes > 0 else 0
            options_with_votes.append({
                'id': option.id,
                'text': option.option_text,
                'votes': vote_count,
                'percentage': percentage,
                'is_voted': option.id in user_voted_options
            })
    else:
        total_votes = voting.vote_count()
        
        for option in voting.options.all():
            vote_count = option.vote_count()
            percentage = (vote_count / total_votes * 100) if total_votes > 0 else 0
            options_with_votes.append({
                'id': option.id,
                'text': option.option_text,
                'votes': vote_count,
                'percentage': percentage,
                'is_voted': option.id in user_voted_options
            })
    
    comments = voting.comments.all()
    
    context = {
        'page_title': voting.title,
        'voting': voting,
        'options': options_with_votes,
        'total_votes': total_votes,
        'user_voted': user_vote.exists(),
        'comments': comments,
        'is_author': voting.author == request.user,
        'current_page': 'votings',
    }
    
    return render(request, 'voting_detail.html', context)


@login_required(login_url='/login/')
def create(request):
    """Создание нового голосования"""
    
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        multiple_choice = request.POST.get('multiple_choice') == 'on'
        options_text = request.POST.getlist('option')
        
        errors = []
        
        if not title:
            errors.append('Название голосования не может быть пустым.')
        if not description:
            errors.append('Описание не может быть пустым.')
        
        options_text = [opt.strip() for opt in options_text if opt.strip()]
        if len(options_text) < 2:
            errors.append('Требуется минимум 2 варианта ответа.')
        if len(options_text) > 20:
            errors.append('Максимум 20 вариантов ответа.')
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'create.html', {
                'page_title': 'Создать голосование',
                'title': title,
                'description': description,
                'multiple_choice': multiple_choice,
                'default_options': 3,
            })
        
        # Создаём голосование
        voting = Voting.objects.create(
            title=title,
            description=description,
            multiple_choice=multiple_choice,
            author=request.user,
        )
        
        # Создаём варианты ответов
        for option_text in options_text:
            VotingOption.objects.create(voting=voting, option_text=option_text)
        
        messages.success(request, 'Голосование успешно создано!')
        return redirect('voting_detail', voting_id=voting.id)
    
    context = {
        'page_title': 'Создать голосование',
        'default_options': 3,
        'current_page': 'create',
    }
    
    return render(request, 'create.html', context)


@login_required(login_url='/login/')
@require_http_methods(["POST"])
def add_comment(request, voting_id):
    """Добавление комментария"""
    voting = get_object_or_404(Voting, id=voting_id, is_active=True)
    content = request.POST.get('content', '').strip()
    
    if not content:
        messages.error(request, 'Комментарий не может быть пустым.')
    else:
        Comment.objects.create(voting=voting, author=request.user, content=content)
        messages.success(request, 'Комментарий добавлен.')
    
    return redirect('voting_detail', voting_id=voting_id)


@login_required(login_url='/login/')
def my_votings(request):
    """Мои голосования"""
    votings = Voting.objects.filter(author=request.user).prefetch_related('options')
    
    context = {
        'page_title': 'Мои голосования',
        'votings': votings,
        'current_page': 'my_votings',
    }
    
    return render(request, 'my_votings.html', context)