# RealityCheck AI

**Multimodal AI-Powered Fake Content Detection and Digital Media Forensics Platform**

RealityCheck AI is a full-stack digital media forensics platform designed to analyze images, videos, audio recordings, and text for indicators of AI generation, manipulation, synthetic media, and misleading claims.

## Core Principles

- **Evidence-Based Reporting:** Never automatically label content as definitely real or fake from an uncalibrated score.
- **Transparency:** Display individual model scores, forensic indicators, uncertainty levels, and explicit model limitations.
- **Security First:** Uploaded files are treated as untrusted input, validated by MIME/magic bytes, isolated during processing, and protected via Supabase Row Level Security (RLS).

## Architecture

- **Frontend:** React 18, TypeScript, Tailwind CSS, Vite, Lucide Icons, Recharts
- **Backend:** Python, FastAPI, Pydantic, PyTorch, OpenCV, Hugging Face Transformers, Librosa, FFmpeg
- **Database & Auth:** Supabase PostgreSQL, Supabase Auth, Supabase Storage

## Project Structure

```text
RealityCheckAI/
├── frontend/          # React + TypeScript + Tailwind CSS + Vite
├── backend/           # FastAPI + ML/Forensic analyzers
├── ml_models/         # Model configs, registries, and documentation
├── supabase/          # SQL migrations & RLS policies
├── docs/              # Architecture, API, and testing documentation
├── docker-compose.yml
└── .env.example
```

## Quick Start

### 1. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 2. Backend
```bash
cd backend
python -m venv .venv
# Activate venv, then:
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
