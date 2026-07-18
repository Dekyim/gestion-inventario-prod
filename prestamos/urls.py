from django.urls import path
from . import views
from .views import PrestamoDataTable

urlpatterns = [
    path('', views.lista_prestamos, name="lista_prestamos"),
    path('datatable/', PrestamoDataTable.as_view(), name="prestamos_datatable"),
    path('nuevo/', views.form_prestamos, name="nuevo_prestamo"),
    path('editar/<int:id>', views.form_prestamos, name="editar_prestamo"),
    path('<int:id>/detalles/', views.lista_prestamo_detalles, name="lista_prestamo_detalles"),
    path('<int:id>/detalles/nuevo/', views.form_prestamo_detalle, name="nuevo_prestamo_detalle"),
    path('<int:id>/devolucion/', views.form_devolucion, name="form_devolucion"),
    path('<int:id>/prestamo_en_curso/', views.prestamo_en_curso, name="prestamo_en_curso"),
    path('<int:id>/confirmar/', views.confirmar_prestamo, name="confirmar_prestamo"),
    path('<int:id>/aceptar/', views.aceptar_prestamo, name="aceptar_prestamo"), 
    path('<int:id>/rechazar/', views.rechazar_prestamo, name="rechazar_prestamo"),
    path('<int:id>/extension/', views.extension_prestamo, name="extension_prestamo"),
    path('<int:id>/correo_mora/', views.enviar_correo_prestamo_en_mora, name="enviar_correo_prestamo_en_mora"),  
    path('<int:id>/devuelto_correctamente/', views.devuelto_correctamente, name="devuelto_correctamente"), 
    path('<int:id>/devuelto_con_irregularidad/', views.devuelto_con_irregularidad, name="devuelto_con_irregularidad"), 
    path('<int:id>/cambiar_devuelto_correctamente/', views.cambiar_devuelto_correctamente, name="cambiar_devuelto_correctamente"), 
    path('estudiante/', views.lista_prestamos_estudiante, name="lista_prestamos_estudiante"),
    path('estudiante/<int:id>/volver/', views.volver_atras_prestamo, name="volver_atras_prestamo"),
    path('estudiante/nuevo/', views.crear_prestamo_estudiante, name="crear_prestamo_estudiante"),
    path('estudiante/<int:id>/detalles/nuevo/', views.form_prestamo_detalle_estudiante, name="nuevo_prestamo_detalle_estudiante"),
    path('estudiante/puede_dar_examen/', views.puede_dar_examen, name="puede_dar_examen"),
    path('dashboard/', views.dashboard, name="dashboard"), 
]