# Smartron HealthIntelligence Platform

**Advanced AI-Powered Healthcare Ecosystem for Predictive Analytics & Real-Time Monitoring**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18-20232A?logo=react&logoColor=61DAFB)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

---

## 🏥 Overview

**Smartron HealthIntelligence** is a next-generation healthcare platform leveraging artificial intelligence to transform patient care from reactive treatment to proactive prevention. Designed for the AI HealthX 2026 Hackathon, this ecosystem integrates real-time vital monitoring, predictive risk analysis, and seamless clinical workflows.

This repository serves as the central hub for the platform's components:

- **`healthintelligence-ai/`**: The core full-stack platform (Backend, AI Services, Main Dashboard).
- **`app/`**: A specialized frontend client application.

---

## 📂 Repository Structure

The project is organized into two primary modules:

### 1. [HealthIntelligence AI Core](./healthintelligence-ai)
The main engine of the platform, featuring a microservices architecture.
- **Backend**: FastAPI services handling authentication, patient data, and business logic.
- **AI Service**: Dedicated Python/PyTorch service for disease prediction and NLP tasks.
- **Frontend**: React-based administrative and clinical dashboard.
- **Infrastructure**: Dockerized environment with PostgreSQL, Redis, and ChromaDB.

*Navigate to `healthintelligence-ai/README.md` for detailed setup instructions.*

### 2. [Client Application](./app)
A modern, lightweight frontend interface built with React + Vite + TypeScript.
- **Purpose**: Rapid, high-performance user interface for specific client-side interactions.
- **Tech**: React, Vite, Tailwind CSS, TypeScript.

*Navigate to `app/README.md` for specific development guidelines.*

---

## ✨ Key Features

- **🤖 AI-Driven Diagnostics**: Machine learning models for disease risk assessment (94% accuracy) and readmission prediction.
- **📡 Real-Time Monitoring**: Continuous tracking of vital signs with instant deterioration alerts.
- **💬 Smart Medical Assistant**: NLP-powered chatbot for patient triage and support.
- **📊 Analytics Dashboard**: Comprehensive data visualization for population health trends.
- **🔒 Secure & Compliant**: Built with FHIR standards and secure authentication protocols.

---

## 🛠️ Technology Stack

**Frontend**
- React 18, TypeScript, Vite
- Tailwind CSS, shadcn/ui

**Backend**
- Python 3.11, FastAPI
- PostgreSQL, Redis, ChromaDB

**AI & Data Science**
- PyTorch, Scikit-learn, Transformers
- Sentence Transformers

**DevOps**
- Docker, Docker Compose

---

## 🚀 Getting Started

To get the full system running locally, we recommend starting with the main core platform.

### Prerequisites
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+

### Quick Launch (Core Platform)

1. **Navigate to the core directory:**
   ```bash
   cd healthintelligence-ai
   ```

2. **Start services with Docker:**
   ```bash
   docker-compose up -d
   ```

3. **Access the platform:**
   - **Frontend**: `http://localhost:3000`
   - **Backend API**: `http://localhost:8000`

For detailed instructions on running specific components or local development without Docker, please refer to the respective `README.md` files in each subdirectory.

---

## 🤝 Contributing

We welcome contributions to any part of the Smartron ecosystem! Please see the [Contributing Guidelines](./healthintelligence-ai/README.md#contributing) for more details.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](./healthintelligence-ai/LICENSE) file for details.

---

**Built with ❤️ by the Smartron Team**
