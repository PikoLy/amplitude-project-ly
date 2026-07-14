# Amplitude → Local Machine → S3 → Snowflake Pipeline

This project automates the ingestion of Amplitude event data into a data warehouse using a staged approach:

Two-step data pipeline:

1. Extracting event data from the Amplitude API and storing it locally
2. Uploading processed files to S3 for downstream ingestion into Snowflake

- Extract raw event data from Amplitude (EU API)
- Decompress and store JSON files locally
- Upload processed files to AWS S3
- Load into Snowflake via external stage

## Part 1: Data Extraction (extract.py)

This script pulls events data from Amplitude, saves it as a zip file, extracts `.gz` files, and converts them into JSON files stored locally.

### Key Features

- Uses Amplitude API
- For testing: fetches yesterday’s data
- Retry logic for API failures
- Logging to file and console
- Handles `.zip` → `.gz` → `.json` extraction
- Cleans up temporary files: temp folder, zips and gzips after unpacking

### Flow Diagram

```
        +----------------------+
        |  Amplitude API       |
        +----------+-----------+
                   |
                   | HTTPS GET (start, end: 1 day)
                   v
        +----------------------+
        |   ZIP file (raw)     |
        |  data/YYYY-MM-DD.zip |
        +----------+-----------+
                   |
                   | unzip .zip
                   v
        +----------------------+
        |   Temp Directory     |
        |   (day folder)       |
        +----------+-----------+
                   |
                   | decompress (.gz)
                   v
        +----------------------+
        |  search for any files|
        |   data/*.json        |
        +----------+-----------+
                   |
                   | cleanup: delete
                   v
        +----------------------+
        |  Ready for upload    |
        |continue with loading |
        +----------------------+
```

# Folder structure during extraction

```
data/
└── YYYYMMDD.zip
    ├── Hour_00.gz → Hour_00.json
    ├── Hour_01.gz → Hour_01.json
    ├── Hour_02.gz → Hour_02.json
    ├── ...
    └── Hour_23.gz → Hour_23.json

After extraction:
data/
└── Hour_00.json
└── Hour_01.json
└── Hour_02.json
└── ...
└── Hour_23.json
```

### Environment Variables

Create a `.env` file:

Amplitude credentials

- AMP_API_KEY
- AMP_SECRET_KEY

### Output

- Local Directory: `data/`
- Format: JSON files nested in gzips and a zip
- Logs: `logs/amplitude_pipeline_<timestamp>.log`

### Notes

- Data pulled is for **previous day** for testing small data volume
- API retries up to 5 times for transient failures
- Empty responses are logged and skipped

---

# Amplitude Loading Pipeline

This part of the project loads the extracted Amplitude JSON files into Amazon S3 and stages them in Snowflake for downstream use. The AWS setup is required first so that Python can upload the files securely and Snowflake can later access the bucket through a storage integration.

The loading workflow includes:

1. Creating an encrypted S3 bucket for the Amplitude files.
2. Creating the required AWS KMS key, IAM user, IAM role, and IAM policies.
3. Connecting Python to S3 with `boto3`.
4. Uploading the extracted JSON files into the S3 bucket, delete local JSON files
5. Configuring Snowflake to read the files from S3 using an external stage.
6. Copying the staged data into a raw Snowflake table.

---

## AWS and Snowflake Setup

Before loading can begin, AWS and Snowflake must be configured for secure access. Snowflake uses a storage integration and external stage to read from S3, rather than connecting directly to local files.

- The AWS setup must be completed before the Python upload script can run.
- Snowflake must be configured with the correct trust relationship before the stage can access S3.
- If the storage integration is recreated, the Snowflake external ID may change and the AWS trust policy must be updated again.

### 1. Create the S3 bucket and KMS key

Create an S3 bucket to store the uploaded Amplitude files. Create a KMS key to encrypt the bucket.

### 2. Create the IAM policy and IAM user

Create an IAM policy that allows the Python uploader to write to the S3 bucket and use the KMS key. Then create an IAM user for the Python script and generate access keys for use in the `.env` file.

```env
AWS_ACCESS_KEY=xxxxxxxxxxxxxxxxxx
AWS_SECRET_KEY=xxxxxxxxxxxxxxxxxx
AWS_REGION=xxxxxxxxxxxxxxxxxx
AWS_BUCKET_NAME=bucket-name
```

### 3. Create the IAM role for Snowflake

Create an IAM role that Snowflake will assume when accessing the S3 bucket. Attach the S3 access policy to this role so Snowflake has permission to read from the bucket path.

### 4. Configure Snowflake storage integration

In Snowflake, create a storage integration that references the IAM role and the allowed S3 location. Then retrieve the Snowflake IAM user ARN and external ID.

### 5. Update the AWS trust policy

Update the AWS role trust policy with the Snowflake IAM user ARN and external ID. This completes the trust relationship between Snowflake and AWS.

---

### Upload flow

```text
Extracted JSON files
    ↓
Python reads AWS credentials from .env
    ↓
boto3 uploads files to S3
    ↓
Files stored in s3://<bucket>/python-import/
```

---

## Snowflake Staging

Once the files are in S3, Snowflake can read them through an external stage. A JSON file format is created first, then an external stage is defined using the storage integration and the S3 path.

1. Create file format
2. Create external stage
3. View files on the stage
4. Load into raw table

---

## Part 2: Upload to S3 + Snowflake Integration

This load.py script uploads the processed JSON files to an S3 bucket and prepares them for Snowflake ingestion.

### Key Features

- Uploads all files from local `data/` directory
- Writes logs for each upload
- Deletes local files after successful upload
- Uses AWS credentials via `.env`

### Flow Diagram

```
        +----------------------+
        |   Local JSON files   |
        |     data/*.json      |
        +----------+-----------+
                   |
                   | upload
                   v
        +----------------------+
        |     AWS S3 Bucket    |
        |  s3://bucket/python- |
        |        import/       |
        +----------+-----------+
                   |
                   | Snowflake External Stage
                   v
        +----------------------+
        |     Snowflake        |
        |  (COPY INTO table)   |
        +----------------------+
```

### Environment Variables

- AWS_ACCESS_KEY=your_access_key
- AWS_SECRET_ACCESS_KEY=your_secret
- AWS_BUCKET_NAME=your_bucket

### Output

- Files uploaded to:  
  `s3://<bucket_name>/python-import/`

- Logs stored in:  
  `logs/load_<timestamp>.log`

---

## Snowflake (Configured Separately)

S3 and Snowflake setup is not included in the script, but typically involves:

### Steps in Snowflake

1. Create S3 stage

```
CREATE STAGE my_stage
URL = 's3://your-bucket/python-import/'
CREDENTIALS = (AWS_KEY_ID='...' AWS_SECRET_KEY='...');
```

2. Create table

```
CREATE TABLE amplitude_events (...);
```

3. Load data

```
COPY INTO amplitude_events
FROM @my_stage
FILE_FORMAT = (TYPE = JSON);
```
