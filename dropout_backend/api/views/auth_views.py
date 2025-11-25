from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from ..models import Profile


@api_view(["POST"])
def register(request):
    """Registration endpoint. Accepts JSON: {username, password, email (optional), institution, designation, external_id}"""
    data = request.data
    username = data.get("username")
    password = data.get("password")
    email = data.get("email", "")
    institution = data.get("institution")
    designation = data.get("designation")
    external_id = data.get("external_id")

    if not username or not password:
        return Response({"error": "username and password are required"}, status=400)

    if User.objects.filter(username=username).exists():
        return Response({"error": "username already exists"}, status=400)

    try:
        validate_password(password)
    except ValidationError as e:
        return Response({"error": "; ".join(e.messages)}, status=400)

    user = User.objects.create_user(username=username, password=password, email=email)
    user.save()

    # create profile if provided
    try:
        Profile.objects.create(user=user, institution=institution or '', designation=designation or '', external_id=external_id or '')
    except Exception:
        # don't block user creation if profile fails; log in real app
        pass

    return Response({"message": "user created"}, status=201)
