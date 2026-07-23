# Azure Cloud Deployment Specification Guide

This guide details steps to deploy the **Enterprise PPE Safety Platform** on Microsoft Azure.

---

## 🏗️ Architecture Design Overview

- **Compute Layer**: Azure Container Apps (ACA) or Azure Kubernetes Service (AKS). ACA is recommended for lightweight, serverless microservice deployments.
- **Relational Database**: Azure Database for MySQL (Flexible Server).
- **Task Queue Broker**: Azure Cache for Redis.
- **Persistent Storage**: Azure Files mounted as volumes to container instances.

---

## 🚀 Step-by-Step Deployment Instructions

### Step 1: Create Azure Database for MySQL Flexible Server
1. Go to the Azure Portal, search for **Azure Database for MySQL flexible servers**, and click **Create**.
2. Define resource group, server name, and compute size. Set Administrator username and password.
3. In **Networking**, configure Private Access (VNet Integration) to secure connections. Allow access from the Container App VNet subnet.
4. Click **Create** to initialize database.

### Step 2: Set up Azure Container Registry (ACR)
1. Create a secure container registry instance:
   ```bash
   az acr create --resource-group ppe-safety-rg --name ppesafetyregistry --sku Basic
   ```
2. Log in and push Docker container images:
   ```bash
   az acr login --name ppesafetyregistry
   docker tag ppe-backend ppesafetyregistry.azurecr.io/ppe-backend:latest
   docker push ppesafetyregistry.azurecr.io/ppe-backend:latest
   ```

### Step 3: Deploy Azure Container Apps
1. Create an Azure Container Apps Environment inside the integrated Virtual Network.
2. Deploy the backend service:
   - Image: `ppesafetyregistry.azurecr.io/ppe-backend:latest`
   - Set environment variables for database connections (`DATABASE_URL`) and redis URLs (`REDIS_URL`).
   - Setup Azure Storage file share mount at `/app/data` to persist file uploads.
3. Deploy the frontend client app container:
   - Image: `ppesafetyregistry.azurecr.io/ppe-frontend:latest`
   - Set ingress rules: Port 80, external, public traffic allowed.
