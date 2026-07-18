from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    
    class Rol(models.TextChoices):
        ENCARGADO = "ENCARGADO", "Encargado"
        FUNCIONARIO = "FUNCIONARIO", "Funcionario"
        ESTUDIANTE = "ESTUDIANTE", "Estudiante"
        ADMIN = "ADMIN", "Administrador"
    
    class EstadoSolicitud(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        APROBADA = "APROBADA", "Aprobada"
        RECHAZADA = "RECHAZADA", "Rechazada"

    cedula = models.CharField(unique=True,max_length=8)
    rol = models.CharField(max_length=20,choices=Rol.choices,default=Rol.ESTUDIANTE)
    email = models.EmailField(unique=True)
    estado_solicitud = models.CharField(max_length=20,choices=EstadoSolicitud.choices,default=EstadoSolicitud.APROBADA)

    def save(self, *args, **kwargs):
        if self.rol == self.Rol.ADMIN:
            self.is_superuser = True
            self.is_staff = True
        elif self.rol == self.Rol.ENCARGADO:
            self.is_superuser = False
            self.is_staff = True
        elif self.rol == self.Rol.FUNCIONARIO:
            self.is_superuser = False
            self.is_staff = True
        else:
            self.is_superuser = False
            self.is_staff = False
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.username
    
    @property
    def tiene_permiso(self):
        return self.rol in ('ENCARGADO', 'ADMIN')

