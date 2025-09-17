# features/microquests/data.py

"""
Microquest Data Module
======================

Holds in-memory state for microquests.
No quest logic included — strictly for microquest state tracking.

Structures:
-----------
1. MICROQUEST_TEMPLATES : list
   - Loaded microquest templates from the Discord channel.

2. CURRENT_MICROQUEST : dict or None
   - Currently active microquest (if any).

3. ARCHETYPES : list
   - Unique archetype emojis used in the microquests.

4. ACTIVE_ATTEMPTS : dict
   - Global participation tracker.
   - Keyed by microquest ID (mq_id).
   - Value is a set of user IDs who have attempted this microquest.
   - Example: {'mq099': {1412813745096360078, 1413565297436266557}}

5. THREAD_ATTEMPTS : dict
   - Live per-thread tracking for 1-player private threads.
   - Keyed by Discord thread ID.
   - Value is a dict containing:
       - 'quest_id': str (microquest ID)
       - 'player_id': int (Discord user ID)
       - 'timestamp': datetime.datetime (when the attempt started)
       - 'reward': float (reward value for the microquest)
   - Example: {1417344786872139918: {'quest_id': 'mq085', 'player_id': 1412813745096360078, 'timestamp': datetime.datetime.utcnow(), 'reward': 0.0053}}

Author: Your Bot
"""

from datetime import datetime
from typing import Dict, Set, Optional, List

# -----------------------
# Microquest templates
# -----------------------
MICROQUEST_TEMPLATES: List[dict] = []

# Currently active microquest
CURRENT_MICROQUEST: Optional[dict] = None

# Unique archetypes (emoji strings)
ARCHETYPES: List[str] = []

# Private attribute to track last posted microquest
_last_mq_id: Optional[str] = None

# -----------------------
# Participation tracking
# -----------------------

# Global participation tracker: which users have attempted each microquest
ACTIVE_ATTEMPTS: Dict[str, Set[int]] = {}  # {mq_id: set(user_ids)}

# Live per-thread attempts (1 player per private thread)
THREAD_ATTEMPTS: Dict[int, dict] = {}  # {thread.id: {'quest_id': str, 'player_id': int, 'timestamp': datetime, 'reward': float}}
