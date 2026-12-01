
from dataclasses import dataclass

import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


@dataclass
class JWTPrincipal:
    id: int

    @property
    def pk(self):
        return self.id

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    @property
    def is_active(self):
        return True


class JWTAuthentication(BaseAuthentication):

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header:
            return None

        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return None

        token = parts[1]

        if not settings.JWT_PUBLIC_KEY:
            raise AuthenticationFailed(
                "JWT authentication is not configured."
            )

        try:
            payload = jwt.decode(
                token,
                settings.JWT_PUBLIC_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                issuer=settings.JWT_ISSUER,
                audience=settings.JWT_AUDIENCE,
                options={
                    "require": [
                        "exp",
                        settings.JWT_USER_ID_CLAIM,
                        "token_type",
                    ]
                },
            )

            if payload.get("token_type") != "access":
                raise AuthenticationFailed("Access token required.")

            user_id = int(payload[settings.JWT_USER_ID_CLAIM])

        except AuthenticationFailed:
            raise

        except (jwt.PyJWTError, ValueError, TypeError, KeyError):
            raise AuthenticationFailed("Invalid or expired token.")

        return JWTPrincipal(id=user_id), token

    def authenticate_header(self, request):
        return "Bearer"
