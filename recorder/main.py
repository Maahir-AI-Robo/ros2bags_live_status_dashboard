"""Main entry point for ROS2 Recorder."""

import asyncio
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Main entry point."""
    logger.info("Starting ROS2 Recorder...")
    
    try:
        from recorder.config import RecorderConfig
        from recorder.node import RecorderNode
        
        # Load configuration
        config = RecorderConfig.from_env()
        logger.info("Configuration loaded")
        
        # Create and initialize recorder
        recorder = RecorderNode(config)
        await recorder.initialize()
        logger.info("Recorder initialized")
        
        # Start recording with auto-discovery
        session_id = await recorder.start_recording()
        logger.info(f"Recording started: {session_id}")
        
        # Keep running
        try:
            while True:
                await asyncio.sleep(1)
                status = recorder.get_status()
                logger.debug(f"Buffer occupancy: {status['buffer_occupancy']:.1f}%")
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        finally:
            await recorder.stop_recording()
            await recorder.shutdown()
            logger.info("Recorder shutdown complete")
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
