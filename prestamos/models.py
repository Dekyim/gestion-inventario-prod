from django.db import models
from usuarios.models import Usuario
from inventario.models import Recurso, Kit

class Prestamo(models.Model):

    class Estado(models.TextChoices):
        EN_CURSO = "EN_CURSO", "En curso"
        EN_MORA = "EN_MORA", "En mora"
        DEVUELTO = "DEVUELTO", "Devuelto"
        PENDIENTE = "PENDIENTE", "Pendiente"
        EN_ESPERA = "EN_ESPERA", "En espera"
        RECHAZADO = "RECHAZADO", "Rechazado"
        EXPIRADO = "EXPIRADO", "Expirado"
        DEVUELTO_IRREGULARIDAD = "DEVUELTO_IRREGULARIDAD", "Devuelto con irregularidad"
        DEVOLUCION_INICIADA = "DEVOLUCION_INICIADA", "Devolución iniciada"

    estudiante = models.ForeignKey(Usuario, on_delete= models.PROTECT, related_name= "prestamos_estudiante")
    encargado = models.ForeignKey(Usuario, on_delete= models.PROTECT, related_name= "prestamos_encargado", null=True)
    fecha_retiro = models.DateTimeField(null=True)
    fecha_devolucion_prevista = models.DateField()
    estado = models.CharField(max_length=30, choices=Estado.choices, default=Estado.EN_ESPERA)
    correo_enviado = models.BooleanField(default=False)

    def __str__(self):
        return f"Prestamo #{self.id} - {self.estudiante}"

class PrestamoDetalle(models.Model):
    prestamo = models.ForeignKey(Prestamo, on_delete= models.CASCADE)
    recurso = models.ForeignKey(Recurso, on_delete= models.PROTECT)
    kit = models.ForeignKey(Kit, on_delete=models.PROTECT, null=True, blank=True)
    cantidad = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.recurso} x{self.cantidad}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields= ["prestamo", "recurso"],
                name= "unique_prestamo_recurso"
            )
        ]

class Devolucion(models.Model):
    prestamo = models.ForeignKey(Prestamo, on_delete= models.PROTECT)
    fecha = models.DateTimeField(auto_now_add= True)

    def __str__(self):
        return f"Devolucion #{self.id} - Prestamo #{self.prestamo.id}"

class DevolucionDetalle(models.Model):
    devolucion = models.ForeignKey(Devolucion, on_delete= models.CASCADE)
    recurso = models.ForeignKey(Recurso, on_delete= models.PROTECT)
    observaciones = models.TextField(blank= True)
    cantidad_devuelta = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.recurso} x{self.cantidad_devuelta}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields= ["devolucion", "recurso"],
                name= "unique_devolucion_recurso"
            )
        ]
