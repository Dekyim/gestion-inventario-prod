from django.db import models

class Configuracion(models.Model):
    fecha_devolucion_prevista = models.DateField(null=True, blank=True)
    dias_aviso = models.PositiveIntegerField()