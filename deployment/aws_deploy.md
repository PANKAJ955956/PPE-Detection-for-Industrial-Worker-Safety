# AWS Cloud Deployment Specification Guide

This guide details steps to deploy the **Enterprise PPE Safety Platform** on Amazon Web Services (AWS) using ECS, RDS, and ElastiCache.

---

## 🏗️ Architecture Design Overview

- **Routing / Gateway Layer**: AWS Application Load Balancer (ALB) handling SSL/TLS termination, forwarding traffic to Nginx/React on port 80 and backend API containers on port 8000.
- **Compute Layer**: AWS ECS (Elastic Container Service) running on AWS Fargate (serverless containers).
- **Inference Hardware**: AWS ECS Task Definitions configured to use GPU-enabled EC2 instances (`g4dn.xlarge` with NVIDIA T4 GPUs) for high-performance TensorRT/ONNX YOLOv11 runtime operations.
- **Database Persistence**: Amazon RDS instance running MySQL 8.0.
- **Task Broker / Cache**: Amazon ElastiCache running Redis.
- **Storage Layer**: Amazon S3 bucket to save violation image frames, and Amazon EFS (Elastic File System) mounted as persistent volumes to ECS tasks for local PDF report caches.

---

## 🚀 Step-by-Step Deployment Instructions

### Step 1: Spin up Amazon RDS & ElastiCache Redis
1. Navigate to the RDS Dashboard. Click **Create Database**.
2. Select **MySQL Community**, version `8.0.x`.
3. Choose **Production** template. Set Master username (`postgres` or custom) and password. Configure multi-AZ for high availability.
4. Select VPC. Choose Private subnets. Ensure VPC Security Group permits incoming connections from the ECS compute security group on port `3306`.
5. Create an ElastiCache Redis replication group in the private subnets. Ensure port `6379` is open to the ECS security group.

### Step 2: Push Container Images to Amazon ECR
1. Create private ECR repositories: `ppe-backend` and `ppe-frontend`.
2. Authenticate local Docker daemon:
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
   ```
3. Tag and push backend/frontend images:
   ```bash
   docker tag ppe-backend:latest <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/ppe-backend:latest
   docker push <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/ppe-backend:latest
   ```

### Step 3: Configure AWS Systems Manager Parameter Store
Create parameters to serve as environment variables:
- `/ppe/DATABASE_URL`: `mysql+pymysql://<user>:<pass>@<rds_endpoint>:3306/ppe_safety`
- `/ppe/REDIS_URL`: `redis://<elasticache_endpoint>:6379/0`
- `/ppe/SECRET_KEY`: `<secure_signing_key>`

### Step 4: Create ECS Task Definitions & Service Nodes
1. Create a task definition for the backend service:
   - Memory: 4GB, CPU: 2 vCPU (or GPU task configurations).
   - Environment variables loaded from SSM Parameter Store.
   - Volume mounts: Mount Amazon EFS volume at `/app/data` to persist PDF reports and cached frames.
2. Create a task definition for the Nginx proxy and React frontend container.
3. Configure Application Load Balancer target groups routing traffic from public port 80 to Nginx container port 80 and WebSocket/API traffic to backend port 8000.
4. Launch ECS Services on Fargate inside the VPC subnets.
