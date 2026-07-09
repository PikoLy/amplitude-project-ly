# amplitude-project-ly

# pip install

    python-dotenv
    requests

# .gitignore

    data/
    logs/
    *.json
    *.csv
    *.zip

## create extract.py

# import packages

    requests
    json
    zipfile
    os (for file paths)
    from datetime import datetime (only that module)
    time (for sleep function and delay logic)
    logging
    from dotenv import load_dotenv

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
    response -> API call

# create parameters

    start
    end

# configure logging

# create destination folders and filenames

# create status messsages

    'File {filename} sucessfully saved'
    'An error occured'
    'Status code {status}. Retrying. This was attempt {attempt}'
    'Fix something'
    'Error. Status code {status}. Fix it'
