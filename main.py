from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import os
from modules.extract_function import extract_to_json
from modules.load_function import load_to_s3
from modules.logging_function import setup_logger

if __name__ == "__main__":

    timestamp = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
    log_dir = 'logs'

    logger = setup_logger(timestamp,log_dir)
    logger.info('Logger initialised')

    url = 'https://analytics.eu.amplitude.com/api/2/export'
    data_dir = 'data'

    load_dotenv()

    amp_api_key = os.getenv("AMP_API_KEY")
    amp_secret_key = os.getenv("AMP_SECRET_KEY")
    AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    AWS_BUCKET_NAME = os.getenv('AWS_BUCKET_NAME')


    extract_to_json(
        url,
        data_dir,
        timestamp,
        amp_api_key,
        amp_secret_key,
        max_retry=3,
        delay=10   
    )


    load_to_s3(
        AWS_ACCESS_KEY,
        AWS_SECRET_ACCESS_KEY,
        AWS_BUCKET_NAME,
        data_dir
    )