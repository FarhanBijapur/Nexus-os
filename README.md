# Nexus OS

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Architecture](https://img.shields.io/badge/architecture-multi--agent-green)
![Status](https://img.shields.io/badge/status-active-success)
![License](https://img.shields.io/badge/license-OpenSource-lightgrey)

## Overview

Nexus OS is a modular multi-agent orchestration framework built around Large Language Models (LLMs). It demonstrates how independent agents, persistent memory, and orchestration logic can be combined into a unified intelligent system.

The project focuses on clean architecture, modularity, and real-world engineering patterns used in modern AI systems.

It includes:

- Multi-agent orchestration engine  
- Persistent vector memory using FAISS  
- Centralized LLM client abstraction  
- Command-line interface  
- Optional Streamlit web interface  
- Unit-tested core components  

---

## Architecture

Core components:

User Input
↓
Orchestrator
↓
Agent Layer
↓
Memory Layer (FAISS)
↓
LLM Client
↓
Response Output


Each component is isolated, replaceable, and scalable.

---

## Features

### Multi-Agent Architecture

- Clean separation between orchestrator and agents  
- Supports adding specialized agents easily  

### Persistent Memory

- FAISS vector database for semantic storage and retrieval  
- Enables contextual awareness across interactions  

### Modular LLM Integration

- Centralized client abstraction  
- Easily switch between LLM providers  

### CLI Interface

- Lightweight and fast execution  
- Ideal for development and testing  

### Web Interface

- Streamlit frontend for interactive demonstration  
- Visualizes agent interactions  

### Tested Core Logic

- Unit tests for orchestration and memory systems  
- Ensures reliability and correctness  

---

## Repository Structure

Nexus-os/
│
├── agents/
├── core/
├── memory/
├── frontend/
├── tests/
├── main.py
├── requirements.txt
└── README.md


---

## Installation

### 1. Clone repository

git clone https://github.com/FarhanBijapur/Nexus-os.git
cd Nexus-os


### 2. Create virtual environment

Windows:

python -m venv .venv
.venv\Scripts\activate


Linux / Mac:

python -m venv .venv
source .venv/bin/activate


### 3. Install dependencies

pip install -r requirements.txt


---

## Environment Setup

Create a `.env` file in the root directory:

GROQ_API_KEY=your_api_key_here


Do not commit this file.

---

## Usage

### Run CLI

python main.py


---

### Run Web Interface

streamlit run frontend/app.py


---

### Run Tests

pytest


---

## Example Use Cases

- Multi-agent orchestration experiments  
- AI system architecture demonstrations  
- Resume and portfolio project  
- Research prototyping  
- Educational purposes  

---

## Engineering Highlights

This project demonstrates:

- Multi-agent system design  
- Vector database integration  
- Modular architecture  
- Abstraction layers  
- Memory-augmented LLM systems  
- Production-style project structure  

---

## Future Improvements

- Long-term persistent memory  
- Additional specialized agents  
- Async orchestration support  
- Docker deployment  
- REST API interface  

---

## License

Open Source

---

## Author

Farhan Bijapur  
https://github.com/FarhanBijapur
