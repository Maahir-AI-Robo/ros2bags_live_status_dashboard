"""
Plugin System

Extensible plugin framework for dashboard custom panels and features.
"""

import logging
import importlib
from pathlib import Path
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class DashboardPlugin(ABC):
    """Base class for dashboard plugins"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Get plugin name"""
        pass
    
    @abstractmethod
    def get_widget(self):
        """Get plugin widget"""
        pass
    
    def on_load(self):
        """Called when plugin is loaded"""
        pass
    
    def on_unload(self):
        """Called when plugin is unloaded"""
        pass


class PluginManager:
    """Manages dashboard plugins"""
    
    def __init__(self, plugin_dir: str = None):
        self.plugin_dir = Path(plugin_dir or "dashboard_pyqt5/plugins")
        self.plugins = {}
    
    def load_plugins(self):
        """Load all plugins from plugin directory"""
        
        if not self.plugin_dir.exists():
            logger.warning(f"Plugin directory not found: {self.plugin_dir}")
            return
        
        # TODO: Implement plugin loading
        logger.info(f"Loaded plugins from {self.plugin_dir}")
    
    def get_plugin(self, name: str) -> DashboardPlugin:
        """Get plugin by name"""
        
        return self.plugins.get(name)
    
    def list_plugins(self):
        """List all loaded plugins"""
        
        return list(self.plugins.keys())
