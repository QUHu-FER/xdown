import os

# Use environment variables for production
BOT_TOKEN = os.getenv('BOT_TOKEN', '7864101461:AAGC5dvUyQ_AUIRg8RVGJaXbgOO8m96Cc9Y')
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'Quhufs')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'dinero2591')
DEFAULT_CHANNEL = os.getenv('DEFAULT_CHANNEL', 'dinero_555')
DEFAULT_CHANNEL_URL = os.getenv('DEFAULT_CHANNEL_URL', 't.me/dinero_555')

# Environment detection
IS_HEROKU = os.getenv('DYNO') is not None

# Proxy configuration (optional, uncomment if needed)
# PROXY_URL = "http://your-proxy:port"
