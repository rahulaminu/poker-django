from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .forms import RegisterForm


def _home_url(auth_dialog=None):
    url = reverse("dashboard:home")
    if auth_dialog:
        return f"{url}?auth={auth_dialog}"
    return url


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    next_url = request.GET.get("next") or request.POST.get("next", "") or ""

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            if next_url:
                return redirect(_safe_next(next_url, reverse("dashboard:home")))
            return redirect(reverse("dashboard:home"))
        messages.error(request, "Username atau password tidak sesuai.")
        return redirect(f"{_home_url('login')}&next={next_url}")
    else:
        form = AuthenticationForm(request)

    if next_url:
        return redirect(f"{_home_url('login')}&next={next_url}")
    return redirect(_home_url("login"))


def _safe_next(next_url, default):
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts=None):
        return next_url
    return default


@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    next_url = request.GET.get("next") or request.POST.get("next", "") or ""

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if next_url:
                return redirect(_safe_next(next_url, reverse("dashboard:home")))
            return redirect(reverse("dashboard:home"))
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
        return redirect(f"{_home_url('register')}&next={next_url}")
    else:
        form = RegisterForm()

    if next_url:
        return redirect(f"{_home_url('register')}&next={next_url}")
    return redirect(_home_url("register"))


@require_POST
def logout_view(request):
    logout(request)
    return redirect("dashboard:home")
