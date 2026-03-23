import base64
import numpy as np

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import UserProfile, Vote
from django.contrib.auth import get_user_model, authenticate

User = get_user_model()
# ------------------------------
# Helper Functions
# ------------------------------


import requests
import json

# SecuGen Default License

def template_to_vector(template_base64):
    """
    Converts base64 template to a numpy vector for mathematical comparison.
    Skips the common ISO header for better similarity resolution.
    """
    try:
        raw_bytes = base64.b64decode(template_base64)
        # Skip the first 15-20 bytes (Header) to focus on minutiae
        unique_bytes = raw_bytes[15:]
        return np.frombuffer(unique_bytes, dtype=np.uint8)
    except Exception as e:
        print(f"DEBUG: Error decoding template: {e}")
        return np.array([], dtype=np.uint8)

def cosine_similarity(vec1, vec2):
    """
    Computes cosine similarity between two vectors.
    """
    if len(vec1) == 0 or len(vec2) == 0:
        return 0
        
    # Trim to same length
    min_len = min(len(vec1), len(vec2))
    v1 = vec1[:min_len].astype(float)
    v2 = vec2[:min_len].astype(float)

    dot = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 == 0 or norm2 == 0:
        return 0
        
    return dot / (norm1 * norm2)


# ------------------------------
# 1️⃣ REGISTER FINGERPRINT API
# ------------------------------

@api_view(['POST'])
def register_fingerprint(request):
    templates = request.data.get("templates")   # expecting list
    username = request.data.get("username")
    password = request.data.get("password")
    voter_id = request.data.get("voter_id")
    
    if not templates:
        return Response({
            "status": "error",
            "message": "Templates required"
        })

    if len(templates) != 3:
        return Response({
            "status": "error",
            "message": "Exactly 3 fingerprints required"
        })
    
    user = User(username=username)
    user.set_password(password)
    user.save()

    # Create profile manually
# 2️⃣ Update the UserProfile with real data
    profile = user.userprofile
    profile.templates = templates  # actual fingerprint list
    profile.voter_id = voter_id
    profile.save()


    return Response({
        "status": "success",
        "message": "3 Fingerprints registered"
    })


# ------------------------------
# 2️⃣ VERIFY FINGERPRINT API
# ------------------------------




@api_view(['POST'])
def login_view(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({
            'status': 'error',
            'message': 'username and password required'
        }, status=400)

    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({
            'status': 'error',
            'message': 'invalid credentials'
        }, status=401)

    try:
        profile = user.userprofile
    except UserProfile.DoesNotExist:
        return Response({
            'status': 'error',
            'message': 'user profile not found'
        }, status=404)

    return Response({
        'status': 'success',
        'user_id': user.id,
        'username': user.username,
        'voter_id': profile.voter_id,
        'fingerprints': profile.templates
    })


@api_view(['POST'])
def verify_fingerprint(request):
    username = request.data.get('username')
    template = request.data.get('template') or request.data.get('templates')

    if not username:
        return Response({
            'status': 'error',
            'message': 'username required'
        }, status=400)

    if not template:
        return Response({
            'status': 'error',
            'message': 'template required for verification'
        }, status=400)

    if isinstance(template, list):
        if len(template) == 0:
            return Response({
                'status': 'error',
                'message': 'template list is empty'
            }, status=400)
        template = template[0]

    try:
        profile = UserProfile.objects.get(user__username=username)
    except UserProfile.DoesNotExist:
        return Response({
            'status': 'error',
            'message': 'user profile not found'
        }, status=404)

    stored_templates = profile.templates or []
    print(stored_templates)
    if not stored_templates:
        return Response({
            'status': 'error',
            'message': 'no templates registered for this user'
        }, status=404)

    # Manual Math Verification Threshold
    # Note: 0.90 is quite high for real fingers, but good for dummy simulation.
    # Adjusting to 0.70 for better sensitivity with real hardware.
    THRESHOLD = 0.85

    vec2 = template_to_vector(template)

    for stored_template in stored_templates:
        vec1 = template_to_vector(stored_template)
        similarity = cosine_similarity(vec1, vec2)
        
        print(f"DEBUG: Comparing against stored template. Similarity Score: {similarity:.4f}")

        if similarity >= THRESHOLD:
            print(f"DEBUG: MATCH FOUND! Score:{username} {similarity:.4f}")
            return Response({
                'status': 'MATCH',
                'username': username,
                'voter_id': profile.voter_id,
                'similarity_score': float(similarity)
            })
    
    print("DEBUG: NO MATCH FOUND after checking all templates.")

    return Response({
        'status': 'NOT MATCH'
    })


@api_view(['POST'])
def vote(request):
    username = request.data.get('username')
    party = request.data.get('party')

    if not username or not party:
        return Response({
            'status': 'error',
            'message': 'username and party required'
        }, status=400)

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return Response({
            'status': 'error',
            'message': 'user not found'
        }, status=404)

    if Vote.objects.filter(user=user).exists():
        return Response({
            'status': 'error',
            'message': 'user has already voted'
        }, status=400)

    if party not in dict(Vote.PARTY_CHOICES):
        return Response({
            'status': 'error',
            'message': 'invalid party choice'
        }, status=400)

    Vote.objects.create(user=user, party=party)

    return Response({
        'status': 'success',
        'message': 'vote recorded'
    })


@api_view(['GET'])
def vote_counts(request):
    total_votes = Vote.objects.count()
    counts = {}
    for value, label in Vote.PARTY_CHOICES:
        counts[value] = Vote.objects.filter(party=value).count()

    return Response({
        'status': 'success',
        'total_votes': total_votes,
        'party_counts': counts
    })