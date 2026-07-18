from django.db import models

class Recurso(models.Model):
    nombre = models.CharField(max_length=100)
    stock = models.PositiveIntegerField()
    stock_minimo = models.PositiveIntegerField()
    ubicacion = models.CharField(max_length=50)
    activo = models.BooleanField(default=True)
    cantidad_maxima_prestamo = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.nombre

class Kit(models.Model):
    nombre = models.CharField(max_length=50)
    descripcion = models.TextField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class KitDetalle(models.Model):
    recurso = models.ForeignKey(Recurso, on_delete=models.CASCADE)
    kit = models.ForeignKey(Kit, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.kit} - {self.recurso} ({self.cantidad})"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["kit", "recurso"],
                name="unique_kit_recurso"
            )
        ]