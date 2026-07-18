import getpass

from django.core.management.base import BaseCommand

from usuarios.models import Usuario
from configuraciones.models import Configuracion


class Command(BaseCommand):
    help = 'Crea el usuario admin y la configuración inicial'

    def handle(self, *args, **kwargs):
        if not Usuario.objects.filter(username='admin').exists():
            password = self._pedir_password()
            Usuario.objects.create_superuser(
                username='admin',
                password=password,
                cedula='00000000',
                rol='ADMIN'
            )
            self.stdout.write(self.style.SUCCESS('Usuario admin creado.'))
        else:
            self.stdout.write('El usuario admin ya existe.')

        if not Configuracion.objects.filter(pk=1).exists():
            Configuracion.objects.create(
                fecha_devolucion_prevista='2026-12-31',
                dias_aviso=7
            )
            self.stdout.write(self.style.SUCCESS('Configuración inicial creada.'))
        else:
            self.stdout.write('La configuración ya existe.')

    def _pedir_password(self):
        while True:
            password = getpass.getpass('Ingrese la contraseña para el usuario admin: ')
            password_confirm = getpass.getpass('Confirme la contraseña: ')
            if password != password_confirm:
                self.stdout.write(self.style.ERROR('Las contraseñas no coinciden. Intente de nuevo.'))
                continue
            if len(password) < 8:
                self.stdout.write(self.style.ERROR('La contraseña debe tener al menos 8 caracteres.'))
                continue
            return password

