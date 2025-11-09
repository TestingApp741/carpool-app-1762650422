import os
import json
from typing import Any, Dict

class Config:
    """Base configuration."""
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'default_secret_key')
    DEBUG: bool = os.environ.get('DEBUG', 'False').lower() in ('true', '1', 't')
    DATABASE_URI: str = os.environ.get('DATABASE_URI', 'sqlite:///app.db')
    JSON_SORT_KEYS: bool = False

class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG: bool = True
    DATABASE_URI: str = os.environ.get('DEV_DATABASE_URI', 'sqlite:///dev.db')

class TestingConfig(Config):
    """Testing configuration."""
    TESTING: bool = True
    DATABASE_URI: str = os.environ.get('TEST_DATABASE_URI', 'sqlite:///test.db')

class ProductionConfig(Config):
    """Production configuration."""
    DATABASE_URI: str = os.environ.get('PROD_DATABASE_URI', 'sqlite:///prod.db')

CONFIG_OPTIONS: Dict[str, Any] = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}

def load_config(env: str) -> Config:
    """Load configuration based on the environment."""
    if env not in CONFIG_OPTIONS:
        raise ValueError(f"Invalid environment: {env}. Choose from {list(CONFIG_OPTIONS.keys())}.")
    return CONFIG_OPTIONS[env]

def save_config_to_file(config: Config, filename: str) -> None:
    """Save configuration to a JSON file."""
    config_data = {key: value for key, value in config.__dict__.items() if not key.startswith('__')}
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(config_data, f, indent=4)

def load_config_from_file(filename: str) -> Config:
    """Load configuration from a JSON file."""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Configuration file {filename} not found.")
    with open(filename, 'r') as f:
        config_data = json.load(f)
    return Config(**config_data)

def get_config(env: str = 'production', config_file: str = 'config.json') -> Config:
    """Get the configuration for the application."""
    try:
        config = load_config(env)
        save_config_to_file(config, config_file)
        return config
    except Exception as e:
        raise RuntimeError(f"Error loading configuration: {str(e)}") from e