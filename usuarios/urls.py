from django.urls import path
from . import views
from .views import UsuarioDataTable

urlpatterns = [
    path('', views.lista_usuarios, name="lista_usuarios"),
    path('nuevo/', views.form_usuarios, name="nuevo_usuario"),
    path('login/', views.login_view, name= "login"),
    path('logout/', views.logout_view, name= "logout"),
    path('registro/', views.registro_view, name="registro"),
    path('perfil/', views.perfil, name="perfil"),
    path('editar/<int:id>/', views.form_usuarios, name="editar_usuario"),
    path('cambiar_estado/<int:id>/', views.cambiar_estado_usuario, name="cambiar_estado"),
    path('solicitudes/', views.solicitudes_pendientes, name="solicitudes_pendientes"),
    path('solicitudes/aprobar/<int:id>/', views.aprobar_solicitud, name="aprobar_solicitud"),
    path('solicitudes/rechazar/<int:id>/', views.rechazar_solicitud, name="rechazar_solicitud"),
    path('datatable/', UsuarioDataTable.as_view(), name="usuarios_datatable"),
]