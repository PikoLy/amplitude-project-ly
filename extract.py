
import requests
import json
import os
from datetime import datetime, timedelta, timezone
import time
import logging
from dotenv import load_dotenv
from pathlib import Path
import zipfile
import gzip
import shutil
import tempfile 

# load and read env file
load_dotenv()
api_key = os.getenv("AMP_API_KEY")
secret_key = os.getenv("AMP_SECRET_KEY")

#set up logging
timestamp = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
log_dir ='logs'
os.makedirs(log_dir, exist_ok =True)
log_filename = f'{log_dir}/{timestamp}.log'

#loggin handler
handlers=[
    logging.FileHandler(f"logs/amplitude_pipeline_{timestamp}.log"),  # Saves to file
    logging.StreamHandler()                        # Prints to terminal
]
logging.basicConfig(
    format = '%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=handlers
)

"""
logging.basicConfig(
    filename=log_filename,
    format= '%(asctime)s - %(levelname)s - %(message)s',
    level = logging.INFO
)
"""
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
                        # JSON data files saved to a zip folder 'data.zip'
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


# Create a temporary directory for extraction
temp_dir = tempfile.mkdtemp()

# Create local output directory
data_dir = "data"
os.makedirs(data_dir, exist_ok=True)

# Extract the main zip file into the temporary directory
with zipfile.ZipFile(zip_filename, "r") as zip_ref:
    zip_ref.extractall(temp_dir)

# Locate the day folder (assumed to be the numeric folder)
day_folder = next(f for f in os.listdir(temp_dir) if f.isdigit())
day_path = os.path.join(temp_dir, day_folder)

# Walk through the day folder and decompress each .gz file to the data directory
for root, _, files in os.walk(day_path):
    for file in files:
        if file.endswith('.gz'):
            gz_path = os.path.join(root, file)
            json_filename = file[:-3]  # Remove .gz extension
            output_path = os.path.join(data_dir, json_filename)
            with gzip.open(gz_path, 'rb') as gz_file, open(output_path, 'wb') as out_file:
                shutil.copyfileobj(gz_file, out_file)


# Delete the temporary directory
shutil.rmtree(temp_dir)git add
os.remove(zip_filename)

print("All files extracted to the 'data' directory!")


