from django.core.management.base import BaseCommand
from prestamos.views import actualizar_estados

class Command(BaseCommand):
    help = 'Actualiza el estado de los préstamos'

    def handle(self, *args, **kwargs):
        actualizar_estados()
        self.stdout.write('Estados actualizados')