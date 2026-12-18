from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST


def _home_url(auth_dialog=None):
    url = reverse("dashboard:home")
    if auth_dialog:
        return f"{url}?auth={auth_dialog}"
    return url


@require_POST
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    form = AuthenticationForm(request, data=request.POST)
    if form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard:home")

    messages.error(request, "Username atau password tidak sesuai.")
    return redirect(_home_url("login"))


@require_POST
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    form = UserCreationForm(request.POST)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard:home")

    for errors in form.errors.values():
        for error in errors:
            messages.error(request, error)
    return redirect(_home_url("register"))


@require_POST
def logout_view(request):
    logout(request)
    return redirect("dashboard:home")
