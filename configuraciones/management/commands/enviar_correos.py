from django.core.management.base import BaseCommand
from prestamos.views import enviar_correo_aviso

class Command(BaseCommand):
    help = 'Envía correo avisando que se está por vencer un préstamo'

    def handle(self, *args, **kwargs):
        enviar_correo_aviso()
        self.stdout.write('Correos enviados')