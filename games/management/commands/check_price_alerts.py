"""
Management command: check_price_alerts

Revisa todas las alertas activas y envía email cuando el precio actual
es menor o igual al precio objetivo del usuario.

Uso:  python manage.py check_price_alerts
Cron:  */30 * * * * cd /path/to/project && python manage.py check_price_alerts
"""
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

from games.models import AlertasPrecios


class Command(BaseCommand):
    help = 'Revisa alertas de precio activas y notifica a usuarios cuando se cumple su objetivo.'

    def handle(self, *args, **options):
        alertas = (
            AlertasPrecios.objects
            .filter(esta_activa=True)
            .select_related(
                'usuario',
                'oferta__juego',
                'oferta__tienda',
                'oferta__codigo_moneda',
            )
        )

        notificadas = 0
        for alerta in alertas:
            oferta = alerta.oferta
            if oferta.precio_actual <= alerta.precio_objetivo:
                try:
                    html_message = render_to_string('games/email_price_alert.html', {
                        'alerta': alerta,
                        'oferta': oferta,
                        'usuario': alerta.usuario,
                    })
                    plain_message = strip_tags(html_message)

                    send_mail(
                        subject=f'GameScout — ¡{oferta.juego.titulo} bajó de precio!',
                        message=plain_message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[alerta.usuario.correo_electronico],
                        html_message=html_message,
                        fail_silently=False,
                    )

                    alerta.esta_activa = False
                    alerta.save(update_fields=['esta_activa'])
                    notificadas += 1

                    self.stdout.write(self.style.SUCCESS(
                        f'✓ Alerta #{alerta.id}: {oferta.juego.titulo} → '
                        f'{alerta.usuario.correo_electronico} '
                        f'(${oferta.precio_actual} ≤ ${alerta.precio_objetivo})'
                    ))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(
                        f'✗ Error enviando alerta #{alerta.id}: {e}'
                    ))

        self.stdout.write(self.style.SUCCESS(
            f'\nListo: {notificadas} alerta(s) notificada(s) de {alertas.count()} activa(s).'
        ))
