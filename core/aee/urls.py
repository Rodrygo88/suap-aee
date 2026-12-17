from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(), name='login'),

    path('', views.listar_estudantes, name='listar_estudantes'),
    path('cadastrar/', views.cadastrar_estudante, name='cadastrar_estudante'),
    path('editar/<int:id>/', views.editar_estudante, name='editar_estudante'),
    path('inativar/<int:id>/', views.inativar_estudante, name='inativar_estudante'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]