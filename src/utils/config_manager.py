"""
Configuration Manager - Load and manage YAML configuration
"""

import yaml
from pathlib import Path
from typing import Any, Dict


class ConfigManager:
    """Manages application configuration from YAML files"""
    
    _instance = None
    _config = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
        return cls._instance
    
    @staticmethod
    def load_config(config_path: str = "./config/config.yaml") -> Dict[str, Any]:
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Configuration dictionary
        """
        config_file = Path(config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_file, 'r') as f:
            ConfigManager._config = yaml.safe_load(f)
        
        return ConfigManager._config
    
    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation key
        
        Args:
            key: Configuration key (e.g., 'model.name')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = ConfigManager._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value if value is not None else default
    
    @staticmethod
    def get_all() -> Dict[str, Any]:
        """Get entire configuration"""
        return ConfigManager._config
