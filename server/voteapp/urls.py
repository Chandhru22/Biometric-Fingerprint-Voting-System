from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_fingerprint),
    path('login/', views.login_view),
    path('verify/', views.verify_fingerprint),
    path('vote/', views.vote),
    path('vote-counts/', views.vote_counts),
]
