import logging
from datetime import datetime
import os
import time
import boto3
import logging

#so the function doesn't get upset
logger = logging.getLogger(__name__)

def load_to_s3(AWS_ACCESS_KEY:str, AWS_SECRET_ACCESS_KEY:str, AWS_BUCKET_NAME:str, data_dir:str):
    # Create S3 Client using AWS Credentials
    s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
    )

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