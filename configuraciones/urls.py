from django.urls import path
from . import views

urlpatterns = [
    path('', views.form_configuraciones, name="configuraciones"),
    path('actualizar_estados/', views.actualizar_estados_view, name="actualizar_estados"),
    path('enviar_correo_aviso/', views.enviar_correo_aviso_view, name="enviar_correo_aviso"),
]