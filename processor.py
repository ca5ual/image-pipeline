import os
import time
import logging
import boto3
from PIL import Image
from botocore.exceptions import ClientError

# 1. Configuration 
BUCKET_NAME = os.getenv("BUCKET_NAME", "auto-scaling-project")
INPUT_PREFIX = "input/"
PROCESSING_PREFIX = "processing/"  # <-- NEW: The "Locking" folder
OUTPUT_PREFIX = "output/"
REGION = os.getenv("AWS_REGION", "us-east-1")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
s3 = boto3.client('s3', region_name=REGION)

def process_s3_image(file_key):
    filename = os.path.basename(file_key)
    # The new temporary home in S3 while we work
    processing_key = f"{PROCESSING_PREFIX}{filename}"
    
    local_input = f"/tmp/{filename}"
    local_output = f"/tmp/processed_{filename}"
    output_key = f"{OUTPUT_PREFIX}processed_{filename}"

    try:
        # --- ATTEMPT TO CLAIM THE FILE ---
        # We copy it to 'processing/' and delete it from 'input/'
        # If two pods do this at once, only one will succeed in the 'delete' step
        logging.info(f"Attempting to claim {file_key}...")
        s3.copy_object(
            Bucket=BUCKET_NAME, 
            CopySource={'Bucket': BUCKET_NAME, 'Key': file_key}, 
            Key=processing_key
        )
        s3.delete_object(Bucket=BUCKET_NAME, Key=file_key)
        # ---------------------------------

        # 1. Download from the 'processing' path
        s3.download_file(BUCKET_NAME, processing_key, local_input)
        
        # 2. Process with Pillow
        with Image.open(local_input) as img:
            logging.info(f"Processing {filename}...")
            img = img.convert("L")
            img.thumbnail((800, 800))
            img.save(local_output)

        # 3. Upload result to S3
        s3.upload_file(local_output, BUCKET_NAME, output_key)
        
        # 4. Cleanup S3: Remove from processing/
        s3.delete_object(Bucket=BUCKET_NAME, Key=processing_key)
        
        logging.info(f"Successfully finished {filename}")

    except ClientError as e:
        # This happens if another pod deleted the file between our 'list' and 'copy'
        logging.warning(f"File {file_key} was already claimed by another node.")
    except Exception as e:
        logging.error(f"Error handling {file_key}: {e}")
    finally:
        for f in [local_input, local_output]:
            if os.path.exists(f):
                os.remove(f)

def run_worker():
    logging.info(f"Worker connected to S3 Bucket: {BUCKET_NAME}")
    while True:
        response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=INPUT_PREFIX)
        
        if 'Contents' in response:
            for obj in response['Contents']:
                key = obj['Key']
                if key != INPUT_PREFIX and key.lower().endswith(('.png', '.jpg', '.jpeg')):
                    process_s3_image(key)
        
        time.sleep(5) # Reduced sleep slightly for faster response

if __name__ == "__main__":
    run_worker()