from django.urls import path
from django.shortcuts import redirect
from . import views
from .views import RecursoDataTable, KitDataTable

urlpatterns = [
    path('', lambda request: redirect('lista_recursos')),
    path('recursos/', views.lista_recursos, name="lista_recursos"),
    path('recursos/datatable/', RecursoDataTable.as_view(), name="recursos_datatable"),
    path('recursos/nuevo/', views.form_recursos, name="nuevo_recurso"),
    path('recursos/editar/<int:id>', views.form_recursos, name="editar_recurso"),
    path('recursos/cambiar_estado/<int:id>', views.cambiar_estado_recurso, name="cambiar_estado_recurso"),
    path('kits/', views.lista_kits, name="lista_kits"),
    path('kits/datatable/', KitDataTable.as_view(), name="kits_datatable"),
    path('kits/nuevo/', views.form_kits, name="nuevo_kit"),
    path('kits/editar/<int:id>', views.form_kits, name="editar_kit"),
    path('kits/cambiar_estado/<int:id>', views.cambiar_estado_kit, name="cambiar_estado_kit"),
    path('kits/<int:id>/recursos/', views.lista_kit_detalles, name="lista_kit_detalles"),
    path('kits/<int:kit_id>/recursos/nuevo/', views.form_kit_detalles, name="nuevo_kit_detalle"),
    path('kits/<int:kit_id>/recursos/editar/<int:detalle_id>', views.form_kit_detalles, name="editar_kit_detalle"),
    path('kits/<int:id>/recursos/eliminar', views.eliminar_kit_detalle, name="eliminar_kit_detalle"),
]