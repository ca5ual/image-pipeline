# Serverless Auto-Scaling Image Processor

This project shows how images can be automatically processed using cloud storage and container-based workers. When an image is uploaded to the cloud, Kubernetes runs Docker containers that process it and save the finished result back to storage.

## Project Overview
This microservice monitors an S3 bucket for new image uploads, processes them (converting to grayscale and resizing), and stores the results. 

---

## Tech Stack
* **Language:** Python 3.12
* **Libraries:** Boto3 (AWS SDK), Pillow (Image Processing)
* **Infrastructure:** AWS S3, Kubernetes (Pods, Deployments)
* **Tools:** Docker, Minikube

---

## Workflow & Architecture

The process follows a 4-stage State Machine within S3:
1.  **Input:** User uploads images to the `input/` folder.
2.  **Claim:** Workers scan `input/`. The first available worker moves the file to `processing/`. This "hides" the file from other workers, preventing duplicate work.
3.  **Process:** The worker downloads the file, converts it to grayscale, resizes it, and optimizes the output.
4.  **Output:** The result is uploaded to `output/`, and the temporary file in `processing/` is deleted.

### Upload Demonstration
When images enter the system, they are tracked in the S3 bucket:

![S3 File Upload](img/upload.jpg)
*Screenshot: Successful upload of 21 files to the `input/` directory.*

---

## Scalability & Conflict Resolution

The logs below show two parallel worker nodes attempting to process the same files.If Node A "claims" a file, Node B receives a warning and moves to the next available task.

![Worker Logs](img/logs.png)
*Logs show: When a node sees a file already moved by another node, it triggers an `already claimed by another node` warning and continues its loop.*

---

## Results & Performance

Upon completion, all processed images appear in the `output/` directory with the `processed_` prefix.

![S3 Results](img/output.jpg)
*Processed files listed in the `output/` directory.*

### Sample Processing (Before vs. After)

<table>
  <tr>
    <td><b>Before (Original)</b></td>
    <td><b>After (Processed)</b></td>
  </tr>
  <tr>
    <td><img src="img/before.png" width="400"></td>
    <td><img src="img/after.png" width="400"></td>
  </tr>
</table>

**Performance Metrics for Sample Image:**
* **Color Mode:** RGB → Grayscale
* **File Size:** 504 KB → 145.7 KB (~70% reduction)

---

## Deployment Instructions
1.  Configure your AWS Credentials.
2.  Create an S3 bucket with the folders `input/`.
3.  Deploy credentials to Kubernetes:
    ```bash
    kubectl create secret generic aws-creds --from-literal=AWS_ACCESS_KEY_ID=YOUR_ID --from-literal=AWS_SECRET_ACCESS_KEY=YOUR_SECRET
    ```
4.  Apply the deployment manifest:
    ```bash
    kubectl apply -f deployment.yaml
    ```