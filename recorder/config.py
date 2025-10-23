"""Configuration loading and validation for ROS2 Recorder."""

import os
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DiscoveryConfig:
    """Topic discovery configuration."""
    mode: str = "auto"  # "auto" | "manual" | "category"
    exclude_patterns: List[str] = field(default_factory=lambda: ["/rosout", "/parameter_events", "/diagnostics"])
    include_patterns: List[str] = field(default_factory=list)
    priority_topics: List[str] = field(default_factory=list)
    max_topics: int = 50


@dataclass
class QoSConfig:
    """QoS settings configuration."""
    reliability: str = "BEST_EFFORT"
    durability: str = "VOLATILE"
    history: str = "KEEP_LAST"
    depth: int = 10


@dataclass
class BufferingConfig:
    """Message buffering configuration."""
    per_topic_max_size_mb: int = 100
    global_max_size_mb: int = 2048
    flush_interval_seconds: int = 30
    alignment_window_ms: int = 100
    alert_threshold_percent: int = 80


@dataclass
class StorageConfig:
    """Local storage configuration."""
    local_path: str = "/data/recordings"
    segment_max_size_mb: int = 50
    segment_max_duration_seconds: int = 60
    compression: str = "zstd"  # "none" | "zstd" | "lz4"
    compression_level: int = 3
    encryption_enabled: bool = False
    encryption_algorithm: str = "AES-256-GCM"


@dataclass
class SessionConfig:
    """Session management configuration."""
    auto_start: bool = False
    session_name_template: str = "session_{timestamp}"
    resume_on_restart: bool = True


@dataclass
class TelemetryConfig:
    """Telemetry and monitoring configuration."""
    metrics_port: int = 9090
    metrics_path: str = "/metrics"
    event_bus_uri: str = "ws://localhost:8765/recorder/events"
    log_level: str = "INFO"
    structured_logs: bool = True
    log_file: str = "/data/recordings/logs/recorder.log"


@dataclass
class RecorderConfig:
    """Main recorder configuration."""
    discovery: DiscoveryConfig = field(default_factory=DiscoveryConfig)
    qos: QoSConfig = field(default_factory=QoSConfig)
    buffering: BufferingConfig = field(default_factory=BufferingConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    session: SessionConfig = field(default_factory=SessionConfig)
    telemetry: TelemetryConfig = field(default_factory=TelemetryConfig)

    @classmethod
    def from_file(cls, config_path: str) -> "RecorderConfig":
        """Load configuration from YAML file."""
        with open(config_path, 'r') as f:
            config_dict = yaml.safe_load(f) or {}
        
        recorder_config = config_dict.get('recorder', {})
        
        # Build nested configs
        discovery = DiscoveryConfig(
            **recorder_config.get('discovery', {})
        )
        qos = QoSConfig(
            **recorder_config.get('qos', {}).get('default', {})
        )
        buffering = BufferingConfig(
            **recorder_config.get('buffering', {})
        )
        storage = StorageConfig(
            **recorder_config.get('storage', {})
        )
        session = SessionConfig(
            **recorder_config.get('session', {})
        )
        telemetry = TelemetryConfig(
            **recorder_config.get('telemetry', {})
        )
        
        return cls(
            discovery=discovery,
            qos=qos,
            buffering=buffering,
            storage=storage,
            session=session,
            telemetry=telemetry
        )

    @classmethod
    def from_env(cls) -> "RecorderConfig":
        """Load configuration from environment and defaults."""
        config_path = os.getenv('RECORDER_CONFIG', '/app/config/recorder_config.yaml')
        if Path(config_path).exists():
            return cls.from_file(config_path)
        return cls()
