# AI-Driven Industrial Maintenance Agent

An AI-powered industrial maintenance assistant that monitors machine sensor data, displays machine health information, and helps users understand equipment issues through an AI-based conversational interface.

## Overview

The **AI-Driven Industrial Maintenance Agent** is designed to make industrial machine monitoring and maintenance troubleshooting easier.

It combines simulated machine sensor data, database storage, API services, and a Large Language Model (LLM) to provide a centralized platform for machine monitoring and AI-assisted maintenance support.

Users can view machine readings through a dashboard and interact with an AI assistant to get explanations and troubleshooting guidance.

> **Note:** The current version uses simulated sensor data rather than readings from physical industrial machines.

## Key Features

- **Machine Monitoring:** View machine parameters such as temperature, RPM, torque, and tool wear.
- **Sensor Data Simulation:** Generate sample industrial machine sensor readings.
- **AI Maintenance Assistant:** Ask questions and receive AI-generated maintenance explanations and troubleshooting guidance.
- **Machine Status API:** Retrieve machine information and its latest sensor readings.
- **Interactive Dashboard:** Monitor machine information through a Streamlit interface.
- **Database Integration:** Store machine details and sensor readings using MariaDB.
- **Vector Database:** Integrate ChromaDB for vector-based information retrieval.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Relational Database | MariaDB |
| Vector Database | ChromaDB |
| AI Integration | Groq API |
| Containerization | Docker & Docker Compose |
| API Documentation | Swagger UI |

## System Architecture

1. **Sensor Simulator:** Generates simulated industrial machine readings.
2. **MariaDB:** Stores machine information and sensor logs.
3. **FastAPI:** Provides API endpoints to access machine information and sensor readings.
4. **ChromaDB:** Supports vector-based information retrieval.
5. **Groq LLM:** Powers the AI-based conversational maintenance assistant.
6. **Streamlit Dashboard:** Displays machine information and provides the user interface.

## Project Structure

```text
AI-Driven-Industrial-Maintenance-Agent/
│
├── database/
│   ├── models.py
│   └── ...
│
├── llm/
│   └── agent.py
│
├── scripts/
│   └── sensor_stream.py
│
├── web/
│   └── api.py
│
├── dashboard/
│   └── ...
│
├── data/
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*The structure above is a guide. Adjust it to match the actual files in your repository.*

## Prerequisites

Install the following before running the project:

- Python 3.10+
- Docker Desktop
- Git
- Groq API key

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Driven-Industrial-Maintenance-Agent
```

### 2. Configure Environment Variables

Create your environment file:

```bash
cp .env.example .env
```

Add your Groq API key to `.env`:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep your actual `.env` file private. Never upload API keys to GitHub.

### 3. Start the Application

Build and start the services using Docker Compose:

```bash
docker compose up -d --build
```

### 4. Access the Application

Once the containers are running, access the services:

| Service | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| ChromaDB | http://localhost:8001 |

### 5. Stop the Application

```bash
docker compose down
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health check |
| GET | `/machines/status` | Retrieve machine status information |
| GET | `/machines/{machine_id}` | Retrieve details and latest readings for a machine |

Explore and test the API using the Swagger documentation at:

`http://localhost:8000/docs`

## Example Machine Parameters

The application monitors simulated machine parameters such as:

- Temperature
- Rotations Per Minute (RPM)
- Torque
- Tool Wear
- Machine Status
- Sensor Timestamp

## Future Enhancements

- Integration with real industrial IoT sensors.
- Real-time monitoring using MQTT.
- Machine failure prediction using Machine Learning.
- Interactive visual equipment manuals.
- Component-level maintenance instructions.
- Maintenance history and report generation.
- Cloud deployment for public access.

## Project Goals

The main goal is to develop an intelligent industrial maintenance platform that combines machine monitoring with AI-assisted troubleshooting.

It aims to help users understand machine conditions, access maintenance guidance, and make better-informed maintenance decisions.

# AI-Driven-Industrial-Maintenance-Agent
