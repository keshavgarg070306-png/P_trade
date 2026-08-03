import logging
import os

def setup_logging():
    # Write logs relative to the workspace directory
    log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "binance_bot.log")
    
    # Check if root handlers are already configured (e.g. under FastAPI) to prevent duplicate log records
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format='[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
    else:
        # Add FileHandler if it doesn't exist
        has_file_handler = any(isinstance(h, logging.FileHandler) for h in root_logger.handlers)
        if not has_file_handler:
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(logging.Formatter('[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s'))
            root_logger.addHandler(file_handler)
            
    # Set levels for third party logs
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    
    logger = logging.getLogger("bot")
    logger.setLevel(logging.INFO)
    return logger

logger = setup_logging()
