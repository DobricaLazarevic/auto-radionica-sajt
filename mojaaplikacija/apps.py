from django.apps import AppConfig


class MojaaplikacijaConfig(AppConfig):
    name = 'mojaaplikacija'

    def ready(self):
        import mojaaplikacija.signals
