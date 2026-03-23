from django.apps import AppConfig


class VoteappConfig(AppConfig):
    name = 'voteapp'

    def ready(self):
        import voteapp.models  # Ensure signals are loaded
