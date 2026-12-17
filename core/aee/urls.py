from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('', views.listar_estudantes, name='listar_estudantes'),
    path('cadastrar/', views.cadastrar_estudante, name='cadastrar_estudante'),
    path('editar/<int:id>/', views.editar_estudante, name='editar_estudante'),
    path('inativar/<int:id>/', views.inativar_estudante, name='inativar_estudante'),

    path('peis/', views.listar_peis, name='listar_peis'),
    path('peis/criar/', views.criar_pei, name='criar_pei'),
    path('peis/<int:id>/enviar/', views.enviar_pei_analise, name='enviar_pei_analise'),
    path('peis/<int:id>/aprovar/', views.aprovar_pei, name='aprovar_pei'),
    path('peis/<int:id>/devolver/', views.devolver_pei, name='devolver_pei'),
    path('peis/<int:id>/editar/', views.editar_pei, name='editar_pei'),
    path('peis/<int:id>/nova-versao/', views.criar_nova_versao, name='criar_nova_versao'),

    path('acompanhamentos/cadastrar/', views.cadastrar_acompanhamento, name='cadastrar_acompanhamento'),
    path('estudantes/<int:id>/acompanhamentos/', views.listar_acompanhamentos, name='listar_acompanhamentos'),

    path('painel/', views.painel_equipe, name='painel_equipe'),
]