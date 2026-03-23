from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# class Fingerprint(models.Model):
#     templates = models.JSONField()  
#     voter_id = models.CharField(max_length=20)
#     created_at = models.DateTimeField(auto_now_add=True)
    
    # def __str__(self):
    #     return self.created_at

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    templates = models.JSONField()
    voter_id = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.user.username

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        # Only create if no profile exists
        if not hasattr(instance, 'userprofile'):
            UserProfile.objects.create(user=instance, templates=[], voter_id='')

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()


class Vote(models.Model):
    PARTY_CHOICES = [
        ('party_a', 'Party A'),
        ('party_b', 'Party B'),
        ('party_c', 'Party C'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vote')
    party = models.CharField(max_length=20, choices=PARTY_CHOICES)
    voted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} -> {self.party}"    
