# features/commands/__init__.py

"""
UrbanAlchemy Commands Package
----------------------------

Dynamically loads all command cogs in the `features.commands` directory.
Any new cog added here will automatically be registered without modifying this file.
"""

import os
import importlib
from discord.ext import commands

def setup(bot: commands.Bot):
    """
    Dynamically registers all cogs in this directory with the Discord bot_test.

    Args:
        bot: Instance of commands.Bot
    """
    commands_dir = os.path.dirname(__file__)

    for filename in os.listdir(commands_dir):
        if filename.endswith(".py") and filename not in ("__init__.py", "devnotes.py"):
            module_name = f"{__name__}.{filename[:-3]}"  # strip .py
            module = importlib.import_module(module_name)

            # Look for a class that inherits from commands.Cog
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if isinstance(attr, type) and issubclass(attr, commands.Cog):
                    bot.add_cog(attr(bot))
                    print(f"[INIT] Registered cog: {attr_name}")
