# AMPITUDE EXTRACT OVERVIEW PLAN

1. PREPARE

   - Load API credentials from .env
   - Create logs/ folder
   - Create data/ folder
   - Build timestamped filenames for data output and logs
   - test reading .env
   - exclude data in .gitignore

2. DOWNLOAD EXPORT

   - Call Amplitude export API for yesterday's data
   - Use retry logic if the request fails
   - FINAL STEP: save the response as a .zip file in data/

# BONUS

3. STAGE THE FILES

   - Create data/staging/
   - Create data/json/

4. UNPACK OUTER ZIP

   - Open the downloaded .zip
   - Extract its contents into data/staging/

5. UNPACK INNER GZIP FILES

   - Search data/staging/ recursively for all .gz files
   - For each .gz file:
     - Decompress it
     - Save the result as a .json file in data/json/
     - Delete the .gz file after successful extraction

6. CLEAN UP
   - Delete the original outer .zip file
   - Keep only the final .json files in data/json/

## END RESULT

data/
├── json/ -> final JSON files only
└── staging/ -> temporary extraction folder, removed or left empty

## ASCII DIAGRAMM

+-------------------+
|  Local machine    |
|  your script      |
+---------+---------+
          |
          | 1. Load API keys
          |    from .env
          v
+-------------------+
|  Configuration    |
|  logging +        |
|   testing env     |
+---------+---------+
          |
          | 2. Create folders
          |    logs/
          |    data/
          v
+-------------------+
|  Local machine    |
|  ready to run     |
+---------+---------+
          |
          | 3. Send GET request
          |    to Amplitude Export API
          |    for yesterday's data
          v
+-------------------+
|  Amplitude Export |
|  API              |
+---------+---------+
          |
          | 4. Retry failed requests
          |    until success or max_try
          v
+-------------------+
|  Response         |
|  ZIP archive      |
|  of hourly files  |
+---------+---------+
          |
          | 5. Download ZIP
          |    save as timestamped file
          v
+-------------------+
|  Local machine    |
|  data folder saves|
|  raw .zip file    |
+---------+---------+
          |
          | 6. Unzip archive
          |    into staging/
          v
+-------------------+
|  Staging area     |
|  nested files     |
+---------+---------+
          |
          | 7. Find .gz files
          |    recursively
          v
+-------------------+
|  GZIP files       |
|  hourly JSON      |
+---------+---------+
          |
          | 8. Decompress .gz
          |    save as .json
          v
+-------------------+
|  Final JSON files |
|  data/json/       |
+---------+---------+
          |
          | 9. Delete temp files
          |    remove .gz and .zip
          v
+-------------------+
|  Clean output     |
|  JSON only        |
+-------------------+

# TECHNICAL STEPS (describing plan in more detail)

1. pip install

   python-dotenv
   requests

2. .gitignore

   data/
   logs/
   *.zip

   stage/
   json/
   *.json
   *.gzip

## create extract.py

# import packages
    requests
    json
    zipfile
    os (for file paths)
    from datetime import datetime, timedelta, timezone
    time (for sleep function and delay logic)
    logging
    from dotenv import load_dotenv
    from pathlib import Path
    zipfile (for unzipping)
    gzip (for unzipping)
    shutil (to move & delete objects like zip)

# load and read env

# create variables
    url
    data_directory
    timestamp
    filename
    log_name
    log_directory
    max_retry
    delay
    attempt
    response

# create parameters for API
    yesterday
    start
    end

# configure logging
    Level: Info to verify that my code API call is working

# create destination folders and filenames
    data/
    logs/
    staging/
    json/

# create status messsages
    'File {filename} sucessfully saved'
    'An error occured'
    'Status code {status}. Retrying. This was attempt {attempt}'
    'Fix something'
    'Error. Status code {status}. Fix it'


