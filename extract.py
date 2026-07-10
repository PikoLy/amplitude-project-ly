
import requests
import json
import os
from datetime import datetime, timedelta, timezone
import time
import logging
import zipfile
from dotenv import load_dotenv
from pathlib import Path
import zipfile
import gzip
import shutil

# load and read env file
load_dotenv()
api_key = os.getenv("AMP_API_KEY")
secret_key = os.getenv("AMP_SECRET_KEY")

#set up logging
timestamp = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
log_dir ='logs'
os.makedirs(log_dir, exist_ok =True)
log_filename = f'{log_dir}/{timestamp}.log'

logging.basicConfig(
    filename=log_filename,
    format= '%(asctime)s - %(levelname)s - %(message)s',
    level = logging.INFO
)

logger = logging.getLogger()
logger.info('Logger successfully initialized')

# set up variables and parameters
# using EU data residencsy 
url='https://analytics.eu.amplitude.com/api/2/export'
#creating a data directory and error handling, naming the folder data
data_dir = 'data'
#creating the directory/folder
os.makedirs('data', exist_ok=True)
# creating timestamp for filename and format datetime as a string

zip_filename = f'{data_dir}/{timestamp}.zip'
max_retry = 5
attempt = 0
delay = 10

# parameter for api
yesterday = datetime.now(timezone.utc) - timedelta(days=1)
start_str = yesterday.strftime("%Y%m%dT00")
end_str = yesterday.strftime("%Y%m%dT23")
params = {
    "start":start_str,
    "end":end_str
}




# create while loop to save zip/json
while attempt < max_retry:
    response = requests.get(url, params=params, auth=(api_key, secret_key), timeout=60)
    status = response.status_code
    if 200 <=status < 300:
        data = response.content
        
        if len(data) > 1:
                try:
                    #save our data locally
                    zip_path = os.path.join(data_dir, f"{timestamp}.zip")
                    with open(zip_path, "wb") as file:
                        file.write(data)
                    print('yay🥳')
                    logger.info(f'File {zip_filename} was successfully saved')
                except Exception as e:
                    logger.error(f'An error occured: {e}')
                    #stop the loop
                break
        else:
                    logger.error('No data returned')
                    break
    elif status <=100 or status >=500:
            #retry but after delay
            time.sleep(delay)
            print('retrying')
            logger.info(f'Status code {status}. Retrying. This was attempt {attempt}')
            attempt+=1
    else:
            print('fix something')
            print(status)
            logger.error(f'Error. Status code {status}. Fix it')
            break
    
# unpack zip 
# creating folder for unpacking and folder for final jsons
stage_dir = "data/staging"
json_dir = "data/json"
os.makedirs(stage_dir, exist_ok=True)
os.makedirs(json_dir, exist_ok=True)

# read zip file and save in stage folder
with zipfile.ZipFile(zip_path, "r") as zf:
    zf.extractall(stage_dir)

# search for any file that ends with .gz in stage folder even if nested
for gz_file in stage_dir.rglob("*.gz"):
    out_path = json_dir / gz_file.name[:-3]
    with gzip.open(gz_file, "rb") as f_in, open(out_path, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    # delete original gz file    
    gz_file.unlink()

zip_path.unlink()

