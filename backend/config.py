import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
print("Loaded API key:", os.getenv("OPENAI_API_KEY"))

class Config:
    """Application configuration class"""
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo')
    
    # Flask Configuration
    FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Game Configuration
    DEFAULT_DICE_PLAYER = int(os.getenv('DEFAULT_DICE_PLAYER', 5))
    DEFAULT_DICE_AI = int(os.getenv('DEFAULT_DICE_AI', 5))
    DEFAULT_SIDES = int(os.getenv('DEFAULT_SIDES', 6))
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment variables. Please create a .env file with your API key.")
        return True
