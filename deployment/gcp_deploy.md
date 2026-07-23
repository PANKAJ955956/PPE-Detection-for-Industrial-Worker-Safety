# GCP Cloud Deployment Specification Guide

This guide details steps to deploy the **Enterprise PPE Safety Platform** on Google Cloud Platform (GCP).

---

## 🏗️ Architecture Design Overview

- **Compute Layer**: Google Cloud Run (fully managed serverless container compute).
- **Database Layer**: Google Cloud SQL (MySQL instance).
- **Task Queue / Broker**: Google Cloud Memorystore for Redis.
- **Storage Layer**: Google Cloud Storage (GCS) buckets for violation images, and Cloud Run volumes for reports persistence.

---

## 🚀 Step-by-Step Deployment Instructions

### Step 1: Create Cloud SQL (MySQL) Instance
1. In the GCP Console, navigate to **SQL** and click **Create Instance**.
2. Select **MySQL**. Define Instance ID, root password, and database region.
3. Under **Connections**, enable **Private IP** (VPC peering) to secure database access. Disable public IP.
4. Click **Create** to provision.

### Step 2: Push Images to Artifact Registry (GAR)
1. Create a Docker repository in Google Artifact Registry:
   ```bash
   gcloud artifacts repositories create ppe-repo --repository-format=docker --location=us-central1
   ```
2. Configure Docker authentication wrapper:
   ```bash
   gcloud auth configure-docker us-central1-docker.pkg.dev
   ```
3. Tag and push backend/frontend Docker images:
   ```bash
   docker tag ppe-backend us-central1-docker.pkg.dev/my-project/ppe-repo/ppe-backend:latest
   docker push us-central1-docker.pkg.dev/my-project/ppe-repo/ppe-backend:latest
   ```

### Step 3: Set up Memorystore for Redis
1. Go to **Memorystore** -> **Redis**. Click **Create Instance**.
2. Configure connection using VPC network integration. Note the IP address and port `6379`.

### Step 4: Deploy Container Services to Cloud Run
1. Deploy the backend service:
   ```bash
   gcloud run deploy ppe-backend \
     --image=us-central1-docker.pkg.dev/my-project/ppe-repo/ppe-backend:latest \
     --vpc-connector=my-vpc-connector \
     --set-env-vars="DATABASE_URL=mysql+pymysql://root:pass@10.x.x.x:3306/ppe_safety,REDIS_URL=redis://10.y.y.y:6379/0" \
     --allow-unauthenticated \
     --region=us-central1
   ```
2. Deploy the frontend client app:
   ```bash
   gcloud run deploy ppe-frontend \
     --image=us-central1-docker.pkg.dev/my-project/ppe-repo/ppe-frontend:latest \
     --allow-unauthenticated \
     --region=us-central1
   ```
   *Note: Nginx routing configurations must point to the backend cloud run service URL.*
