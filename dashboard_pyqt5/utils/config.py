"""
Configuration Loader

Loads dashboard configuration from YAML file.
"""

import yaml
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_config(config_file: str | None = None) -> dict:
    """Load configuration from YAML file"""
    
    if not config_file:
        # Look for config in standard locations
        possible_paths = [
            Path.home() / ".ros2dashboard" / "config.yaml",
            Path("/etc/ros2dashboard/config.yaml"),
            Path("dashboard_config.yaml"),
        ]
        
        for path in possible_paths:
            if path.exists():
                config_file = str(path)
                logger.info(f"Using config: {path}")
                break
    
    if not config_file or not Path(config_file).exists():
        logger.warning("No config file found, using defaults")
        return {
            "server_url": "http://localhost:8000",
            "theme": "dark",
            "update_interval": 1000,
        }
    
    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
            config['config_file'] = config_file
            return config
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return {
            "server_url": "http://localhost:8000",
            "theme": "dark",
        }
