# features/daily_riddle/__init__.py

# Expose the DailyRiddle cog for automatic loading
from .loader import DailyRiddle

def setup(bot):
    """Standard discord.py cog setup function."""
    bot.add_cog(DailyRiddle(bot))
