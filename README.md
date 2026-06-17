# MustaqbilAI

MustaqbilAI is a multi-agent AI future navigator that helps citizens discover government schemes, scholarships, skill development programs, career opportunities, and personalized future roadmaps and action plans. The system utilizes multiple AI agents collaborating together to build a personalized success strategy.

## Installation Steps

1. Clone this repository.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Environment Variable Configuration

Create a `.env` file in the root directory and add the following keys:

```env
OPENAI_API_KEY=
MODEL_NAME=gpt-4o-mini
VECTOR_DB_PATH=./vector_db
DATA_DIRECTORY=./data
```

## How to Launch the Application

To start the Streamlit application, run the following command from the root of the project:

```bash
streamlit run app.py
```

## Overview of the Multi-Agent Workflow

MustaqbilAI uses a collaborative multi-agent system:
1. **Citizen Analyst**: Performs a deep-dive analysis of the citizen's profile to understand their context, background, and goals.
2. **Opportunity Hunter**: Explores government schemes and scholarships relevant to the citizen's profile.
3. **Career Strategist**: Identifies suitable career options and maps out skill programs.
4. **Risk & Gap Analyzer**: Assesses potential barriers, skills gaps, and risks the citizen might face.
5. **Future Self Agent**: Projects the citizen's future milestones and plans (1-year, 3-year, and 5-year outlooks).
6. **Action Planner**: Consolidates recommendations and roadmap steps into a clear, day-by-day or week-by-week action plan.
7. **Crew Manager**: Orchestrates the workflow and execution sequence of all agents.

## Overview of the RAG Knowledge Base

The Retrieval-Augmented Generation (RAG) system ingests local unstructured and structured data to keep agents updated with verified information:
- **Data Ingestion**: PDF, CSV, and text files containing government scheme details, scholarships, career guides, and skill programs are stored in the `data/` subdirectories.
- **Vector Indexing**: Documents are loaded, split into chunks, and embedded using OpenAI embeddings, then stored in a FAISS vector database.
- **Context Retrieval**: During a run, retriever tools query the FAISS index to supply relevant context directly to the agents, ensuring all recommendations are accurate and grounded in real opportunities.
