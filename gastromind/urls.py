from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("api/generate", views.api_generate_menu, name="generate"),
    path("api/save", views.api_save_menu, name="save"),
    path("my-menus", views.saved_menus, name="saved_menus"),
    path("api/delete/<int:menu_id>", views.api_delete_menu, name="delete_menu"),
]
