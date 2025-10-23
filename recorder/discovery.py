"""Topic discovery and filtering for ROS2."""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class TopicInfo:
    """Information about a discovered topic."""
    name: str
    message_type: str
    qos: Dict
    publisher_count: int


class TopicDiscovery:
    """Discovers and filters ROS2 topics."""
    
    def __init__(self, node, config: Dict):
        """
        Initialize topic discovery.
        
        Args:
            node: ROS2 node instance
            config: Discovery configuration
        """
        self.node = node
        self.config = config
        self.include_patterns = [re.compile(p) for p in config.get('include_patterns', [])]
        self.exclude_patterns = [re.compile(p) for p in config.get('exclude_patterns', [])]
        self.priority_topics = config.get('priority_topics', [])
        self.discovered_topics: Dict[str, TopicInfo] = {}
        
    def discover_topics(self) -> List[TopicInfo]:
        """
        Discover all available topics.
        
        Returns:
            List of discovered topics with metadata
        """
        if not self.node:
            return []
            
        try:
            topic_names_and_types = self.node.get_topic_names_and_types()
            topics = []
            
            for topic_name, types in topic_names_and_types:
                if not self._should_include(topic_name):
                    continue
                
                message_type = types[0] if types else "unknown"
                
                topic_info = TopicInfo(
                    name=topic_name,
                    message_type=message_type,
                    qos=self._get_qos_for_topic(topic_name),
                    publisher_count=len(self.node.get_publishers_info_by_topic(topic_name))
                )
                topics.append(topic_info)
                self.discovered_topics[topic_name] = topic_info
            
            # Sort by priority
            topics.sort(key=lambda t: (
                not (t.name in self.priority_topics),
                t.name
            ))
            
            # Limit to max topics
            max_topics = self.config.get('max_topics', 50)
            return topics[:max_topics]
        except Exception as e:
            print(f"Error discovering topics: {e}")
            return []
    
    def get_topic_type(self, topic: str) -> str:
        """
        Get message type for a topic.
        
        Args:
            topic: Topic name
            
        Returns:
            Fully qualified message type
        """
        if topic in self.discovered_topics:
            return self.discovered_topics[topic].message_type
        
        if not self.node:
            return "unknown"
            
        try:
            topic_names_and_types = self.node.get_topic_names_and_types()
            for topic_name, types in topic_names_and_types:
                if topic_name == topic:
                    return types[0] if types else "unknown"
        except Exception:
            pass
        
        return "unknown"
    
    def get_topic_qos(self, topic: str) -> Dict:
        """
        Determine QoS settings for a topic.
        
        Args:
            topic: Topic name
            
        Returns:
            QoS profile dictionary
        """
        return self._get_qos_for_topic(topic)
    
    def filter_topics(self, topics: List[str]) -> List[str]:
        """
        Apply include/exclude filters to topic list.
        
        Args:
            topics: List of topic names
            
        Returns:
            Filtered list of topic names
        """
        filtered = []
        for topic in topics:
            if self._should_include(topic):
                filtered.append(topic)
        return filtered
    
    def _should_include(self, topic: str) -> bool:
        """Check if topic should be included based on filters."""
        # Check exclude patterns
        for pattern in self.exclude_patterns:
            if pattern.match(topic):
                return False
        
        # Check include patterns (if any specified)
        if self.include_patterns:
            for pattern in self.include_patterns:
                if pattern.match(topic):
                    return True
            return False
        
        return True
    
    def _get_qos_for_topic(self, topic: str) -> Dict:
        """Get QoS settings for a topic."""
        # Check for overrides in config
        overrides = self.config.get('qos_overrides', {})
        if topic in overrides:
            return overrides[topic]
        
        # Return defaults
        return {
            'reliability': self.config.get('default_reliability', 'BEST_EFFORT'),
            'durability': self.config.get('default_durability', 'VOLATILE'),
            'history': self.config.get('default_history', 'KEEP_LAST'),
            'depth': self.config.get('default_depth', 10)
        }
