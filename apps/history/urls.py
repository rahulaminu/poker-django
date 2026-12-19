from django.urls import path

from . import views

from .tutorial import tutorial_view  

app_name = "history"

urlpatterns = [
    path("", views.history_list, name="list"),
    path("tutorial/", tutorial_view, name="tutorial"),
    path("<uuid:pk>/", views.history_detail, name="detail"),
]
