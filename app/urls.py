from django.contrib import admin
from django.urls import path
from django.views.generic.base import RedirectView
from core import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

# Urls do sistema, sendo que cada uma chama uma view específica, que é responsável por renderizar o template html.

urlpatterns = [
    path('admin/', admin.site.urls),
    path('index/', views.index, name='index'),
    path('', RedirectView.as_view(url='/index/')),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('login/', views.login_view, name='login'),
    path('minha_area/', views.minha_area, name='minha_area'),
    path('logout/', views.logout_view, name='logout'),
    path('complemento_cadastro/', views.complemento_cadastro, name='complemento_cadastro'),
    #path('edtar_cadastro/', views.editar_cadastro, name='editar_cadastro'),
    path('resultado_pesquisa/', views.resultado_pesquisa, name='resultado_pesquisa'),
    path('perfil_atleta/<int:pk>/', views.perfil_atleta, name='perfil_atleta'),
    path('perfil_treinador/<int:pk>/', views.perfil_treinador, name='perfil_treinador'),
    path('perfil_clube/<int:pk>/', views.perfil_clube, name='perfil_clube'),
    path('pesquisa_dinamica/', views.pesquisa_dinamica_view, name='pesquisa_dinamica'),
    path('upload-profile-picture/', views.upload_profile_picture, name='upload_profile_picture'),
    path('reset_password/', views.reset_password_view, name='reset_password'),
    path('reset/<uidb64>/<token>/', views.reset_password_confirm, name='reset_password_confirm'),
    path('cadastro_partida/', views.jogo_view, name='cadastro_partida'),
    path('cadastro_treino/', views.treino_view, name='cadastro_treino'),
    path('solicitar_edicao_cadastro', views.solicitar_edicao_cadastro, name='solicitar_edicao_cadastro'),
    path('adicionar_historico/<int:atleta_id>/', views.adicionar_historico, name='adicionar_historico'),
    path('reset_password_user_logged/', views.reset_password_user_logged, name='reset_password_user_logged'),
    path('download_resultados/', views.download_resultados, name='download_resultados'),



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)