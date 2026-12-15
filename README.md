# Studcess

An AI study assistant that helps students prepare for exams using their own course material.

Studcess is powered by retrieval-augmented generation (RAG): you upload your course materials, and then it bases its answers on them.

## Features

- **Study plans:** choose a course, an exam date and the topics to review
- **Chat:** ask questions about the course material
- **Theory pages:** generate a summary for each topic
- **Exercises:** practise with true/false, multiple-choice and open questions
- **Mock exams:** generate a practice exam modelled on past exams
- **Dashboard:** track completion and accuracy by topic

Supported courses: calculus, imperative programming and computer architecture.

## Built with

Python, Streamlit, Supabase (PostgreSQL and pgvector), OpenRouter and Docling.

## Setup

### Requirements

- Python 3.14 or later
- [uv](https://docs.astral.sh/uv/)
- A [Supabase](https://supabase.com) project
- An [OpenRouter](https://openrouter.ai) API key with credits

### 1. Install

```bash
git clone https://github.com/AlexisKueny/studcess.git
cd studcess
uv sync
```

### 2. Create the database

In the Supabase SQL editor, run `backend/sql/vector_db_v4.sql`.

### 3. Add your keys

Create a `.env` file in the project root:

```env
OPENROUTER_SDK_KEY=your_openrouter_key
VECTOR_DB_URL=https://your-project.supabase.co
VECTOR_DB_KEY=your_supabase_secret_key
```

### 4. Load course material

Course documents are not included in this repository. Place your PDFs in `backend/sample-data` to preload them like the example below:

```text
backend/sample-data/
├── Course_1/
└── Course_2/
    ├── Theory/
    ├── Exercises/
    └── Exam/
```

Each course uses the same subfolders. Then run:

```bash
uv run python backend/load_samples.py
```

The first run can take a while because Docling downloads its models. You can also upload documents in the app when creating a study plan.

### 5. Start the app

```bash
uv run streamlit run ui/main.py
```

The app opens at http://localhost:8501.

> The app at this state is only usable locally