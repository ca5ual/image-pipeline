import os
import time
import logging
import shutil
from PIL import Image

# 1. Configuration via Environment Variables
INPUT_DIR = os.getenv("INPUT_DIR", "images/input")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "images/output")
PROCESSED_DIR = os.getenv("PROCESSED_DIR", "images/processed")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "5"))

# 2. Setup logging to stdout
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Ensure directories exist locally
for d in [INPUT_DIR, OUTPUT_DIR, PROCESSED_DIR]:
    os.makedirs(d, exist_ok=True)

def process_image(filename):
    input_path = os.path.join(INPUT_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, f"processed_{filename}")
    archive_path = os.path.join(PROCESSED_DIR, filename)

    try:
        with Image.open(input_path) as img:
            logging.info(f"Processing: {filename} ({img.size})")
            
            # Grayscale + Resize (Maintaining Aspect Ratio)
            img = img.convert("L")
            img.thumbnail((800, 800)) 
            
            img.save(output_path)
        
        # Move original to processed folder so we don't loop
        shutil.move(input_path, archive_path)
        logging.info(f"Done. Saved to {output_path} and archived original.")
        return True

    except Exception as e:
        logging.error(f"Error processing {filename}: {e}")
        # Move failed files to a 'failed' folder in a real scenario
        return False

def run_worker():
    logging.info(f"Worker active. Monitoring {INPUT_DIR} every {POLL_INTERVAL}s...")
    
    while True:
        # Scan for images
        files = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        
        for filename in files:
            process_image(filename)
        
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    run_worker()