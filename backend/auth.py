"""
Firebase Authentication helpers for FastAPI routes.
"""

import os
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

import firebase_admin
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from firebase_admin import auth as firebase_auth
from firebase_admin import exceptions as firebase_exceptions

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    uid: str
    email: str | None = None
    name: str | None = None
    claims: dict[str, Any] = field(default_factory=dict)


def get_firebase_project_id() -> str:
    """Resolve the Firebase project used to validate ID token audience."""
    return (
        os.environ.get("FIREBASE_PROJECT_ID")
        or os.environ.get("GOOGLE_CLOUD_PROJECT")
        or os.environ.get("GCLOUD_PROJECT")
        or "inmuebles-casa"
    )


@lru_cache
def get_firebase_app() -> firebase_admin.App:
    """Initialize Firebase Admin once using Cloud Run application credentials."""
    try:
        return firebase_admin.get_app()
    except ValueError:
        return firebase_admin.initialize_app(
            options={"projectId": get_firebase_project_id()}
        )


def unauthorized(detail: str = "Authentication required") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def require_firebase_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> AuthenticatedUser:
    """Require and verify a Firebase ID token from the Authorization header."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized()

    try:
        claims = firebase_auth.verify_id_token(
            credentials.credentials,
            check_revoked=True,
            app=get_firebase_app(),
        )
    except firebase_auth.ExpiredIdTokenError:
        raise unauthorized("Authentication token expired")
    except firebase_auth.RevokedIdTokenError:
        raise unauthorized("Authentication token revoked")
    except firebase_auth.InvalidIdTokenError:
        raise unauthorized("Invalid authentication token")
    except firebase_exceptions.FirebaseError:
        raise unauthorized("Unable to verify authentication token")
    except ValueError:
        raise unauthorized("Invalid authentication token")

    user = AuthenticatedUser(
        uid=claims["uid"],
        email=claims.get("email"),
        name=claims.get("name"),
        claims=claims,
    )
    request.state.user = user
    return user
