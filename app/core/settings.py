"""Settings module for loading environment variables."""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Credentials
USERNAME = os.getenv('USERNAME')
PASSWORD = os.getenv('PASSWORD')
