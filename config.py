"""
Configuration file for Discord bot
"""

# Channel IDs
TEXT_CHANNEL_ID = 
SERVER_ID =   # Server to clone members from

# Timing settings (in seconds)
MESSAGE_DELAY = 5  # Delay between messages
STATUS_UPDATE_INTERVAL = 5  # How often to update bot status

# Webhook bot settings
MESSAGE_DELAY_MIN = 3  # Minimum delay between webhook messages
MESSAGE_DELAY_MAX = 8  # Maximum delay between webhook messages
MAX_WEBHOOKS = 15  # Maximum number of webhooks to create (Discord limit is 15 per channel)

# File paths
MESSAGES_FILE = "messages.txt"
