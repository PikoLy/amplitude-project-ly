import os
from dotenv import load_dotenv
import boto3
from pathlib import Path
import logging
from datetime import datetime

#set up logging
timestamp = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
log_dir ='logs'
os.makedirs(log_dir, exist_ok =True)
#give loading log a different name then extracting log
log_filename = f'{log_dir}/load_{timestamp}.log'

logging.basicConfig(
    filename=log_filename,
    format= '%(asctime)s - %(levelname)s - %(message)s',
    level = logging.INFO
)

logger = logging.getLogger()
logger.info('Logger successfully initialized')

load_dotenv()

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")

s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)



data_dir = 'data'
files = os.listdir('data')
s3_key = f"python-import/{files}"

for file in files:
    to_upload = f"{data_dir}/{file}"
    s3_key = f"python-import/{file}"
    try:
        s3_client.upload_file(to_upload,AWS_BUCKET_NAME,s3_key)
        logger.info(f'{file} successfully uploaded.')
        #remove the json locally after uploaded to S3 bucket
        os.remove(to_upload)
    except Exception as e:
        logger.error(e)


print(f"Uploaded to s3://{AWS_BUCKET_NAME}/{s3_key}")