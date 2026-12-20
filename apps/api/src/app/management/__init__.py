from app.management import commands

from app.management.commands import (
    Command,
    setup_roles,
)

__all__ = ["Command", "commands", "setup_roles"]
