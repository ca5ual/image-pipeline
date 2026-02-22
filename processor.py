import os
import time
import logging
import boto3
from PIL import Image
from botocore.exceptions import NoCredentialsError

# 1. Configuration - Use your bucket name here!
BUCKET_NAME = os.getenv("BUCKET_NAME", "auto-scaling-project")
INPUT_PREFIX = "input/"
OUTPUT_PREFIX = "output/"
REGION = os.getenv("AWS_REGION", "us-east-1")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Initialize S3 Client
s3 = boto3.client('s3', region_name=REGION)

def process_s3_image(file_key):
    # Define local temporary paths
    filename = os.path.basename(file_key)
    local_input = f"/tmp/{filename}"
    local_output = f"/tmp/processed_{filename}"
    output_key = f"{OUTPUT_PREFIX}processed_{filename}"

    try:
        # 1. Download from S3
        s3.download_file(BUCKET_NAME, file_key, local_input)
        
        # 2. Process with Pillow
        with Image.open(local_input) as img:
            logging.info(f"Processing {file_key}...")
            img = img.convert("L")
            img.thumbnail((800, 800))
            img.save(local_output)

        # 3. Upload result to S3
        s3.upload_file(local_output, BUCKET_NAME, output_key)
        
        # 4. Delete original from input/ to avoid infinite loops
        s3.delete_object(Bucket=BUCKET_NAME, Key=file_key)
        
        logging.info(f"Successfully processed and moved {file_key} to {output_key}")

    except Exception as e:
        logging.error(f"Error handling {file_key}: {e}")
    finally:
        # Cleanup /tmp to keep container light
        for f in [local_input, local_output]:
            if os.path.exists(f):
                os.remove(f)

def run_worker():
    logging.info(f"Worker connected to S3 Bucket: {BUCKET_NAME}")
    while True:
        # List objects in the input/ folder
        response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=INPUT_PREFIX)
        
        if 'Contents' in response:
            for obj in response['Contents']:
                key = obj['Key']
                # Ignore the folder itself and only process images
                if key != INPUT_PREFIX and key.lower().endswith(('.png', '.jpg', '.jpeg')):
                    process_s3_image(key)
        
        time.sleep(10)

if __name__ == "__main__":
    run_worker()