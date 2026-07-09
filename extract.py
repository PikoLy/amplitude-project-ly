
import requests
import json
import os
from datetime import datetime, timedelta, timezone
import time
import logging
import zipfile
from dotenv import load_dotenv

# load and read env file
load_dotenv()
api_key = os.getenv("AMP_API_KEY")
secret_key = os.getenv("AMP_SECRET_KEY")

# set up variables and parameters
# using EU data residencsy 
url='https://analytics.eu.amplitude.com/api/2/export'
timestamp= datetime.now().strftime('%Y-%m-%d %H-%M-%S')
log_dir='logs'
data_dir='data'
max_retry=5
attempt=0
delay=0
yesterday = datetime.now(timezone.utc) - timedelta(days=1)
start_str = yesterday.strftime("%Y%m%dT00")
end_str = yesterday.strftime("%Y%m%dT23")
params = {
    "start":start,
    "end":end
}

logger = logging.getLogger()
logger.info('Logger sucessfully initialized')

# create destination folders and filenames
os.makedirs(log_dir, exist_ok=True)
log_filename= f'{log_dir}/{timestamp}'
os.makedirs(data_dir,exist_ok=True)
data_filename= f'{data_dir}/{timestamp}.json'

# set up logging
logging.basicConfig(
    filename=log_filename,
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# create while loop to save zip/json
response = requests.get(url, params=params, auth=(api_key, secret_key))
status = response.status

# save the file locally

# create error messages
