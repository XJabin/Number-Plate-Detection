import logging

def setup_logging():
    """Configure logging for the application"""
    try:
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('app.log')
            ]
        )
        logging.debug("Logging setup completed successfully.")
    except Exception as e:
        logging.error(f"Failed to set up logging: {str(e)}")
        raise
