"""
Settings management
"""
import yaml
from pathlib import Path
from typing import List


class Settings:
    """Centralized settings"""
    
    def __init__(self):
        self.config_dir = Path(__file__).parent
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """Load config.yaml"""
        config_path = self.config_dir / "config.yaml"
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    @property
    def service_name(self) -> str:
        return self.config['service']['name']
    
    @property
    def service_version(self) -> str:
        return self.config['service']['version']
    
    @property
    def service_host(self) -> str:
        return self.config['service']['host']
    
    @property
    def service_port(self) -> int:
        return self.config['service']['port']
    
    @property
    def kafka_bootstrap_servers(self) -> List[str]:
        return self.config['kafka']['bootstrap_servers']
    
    @property
    def kafka_topic(self) -> str:
        return self.config['kafka']['topic']


# Global settings instance
settings = Settings()
