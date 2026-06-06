"""
Role-Based Access Control (RBAC) permission guards.

These are FastAPI dependencies that can be injected into endpoints to enforce
that only users with the required role can access them.
"""

from fastapi import Depends, HTTPException, status

from app.models.user import User, UserRole


def require_role(*allowed_roles: UserRole):
    """Factory that returns a dependency enforcing the user has one of the
    allowed roles.

    Usage::

        @router.get("/admin-only")
        async def admin_view(
            user: User = Depends(require_role(UserRole.MASTER)),
        ):
            ...
    """

    async def _role_checker(
        current_user: User = Depends(_get_current_user_stub),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_user.role.value}' is not authorized. "
                       f"Required: {[r.value for r in allowed_roles]}",
            )
        return current_user

    return _role_checker


async def _get_current_user_stub() -> User:
    """Placeholder — overridden at runtime via `app.dependency_overrides`
    or by importing `get_current_user` from `app.api.deps`.

    This exists to avoid circular imports between permissions and deps.
    """
    raise NotImplementedError(
        "This stub must be overridden. Use `app.api.deps.get_current_user` instead."
    )
