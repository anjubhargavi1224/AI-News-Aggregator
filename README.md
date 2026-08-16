# AI-Research-LangChain-System
# Orbia AI

### Multi-agent research, orchestrated.

**Orbia AI** is an AI-powered multi-agent research system that autonomously searches the web, gathers relevant information, analyzes sources, generates structured research reports, and critiques the final output for quality.

Instead of relying on a single LLM call, Orbia AI coordinates multiple specialized AI agents through a research pipeline, with each agent responsible for a specific stage of the research process.

🔗 **[Try Orbia AI](https://ai-research-langchain-system-ynzbznevnyevpvyhd8kh2f.streamlit.app/)**

---

## ✨ Features

* 🔎 **Autonomous Web Research** — searches the web for information relevant to the user's research topic
* 📚 **Source Reading & Analysis** — extracts and analyzes information from relevant webpages
* 🤖 **Multi-Agent Architecture** — specialized agents handle different stages of the research workflow
* 📝 **AI Research Report Generation** — synthesizes collected information into a structured report
* 🧠 **Critic Agent** — evaluates the generated research and provides a critical review
* 🎙️ **Voice Input** — allows users to speak their research query instead of typing
* ⚡ **Interactive Streamlit Interface** — simple interface for starting and following research
* 📄 **PDF Export** — download generated research and reports as PDF documents
* 🌐 **Cloud Deployment** — deployed using Streamlit Community Cloud

---

# 🧠 How Orbia AI Works

Orbia AI uses a pipeline of specialized AI components rather than asking one model to perform the entire research task.

```text
                    ┌────────────────────┐
                    │    User Query      │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │    Search Agent    │
                    │                    │
                    │ Finds relevant     │
                    │ web sources        │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │    Reader Agent    │
                    │                    │
                    │ Reads & extracts   │
                    │ useful information │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │    Writer Agent    │
                    │                    │
                    │ Synthesizes the    │
                    │ research           │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │    Critic Agent    │
                    │                    │
                    │ Reviews quality &  │
                    │ completeness       │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │   Final Research   │
                    │      Report        │
                    └────────────────────┘
```

---

# 🤖 AI Agents

## 1. Search Agent

The **Search Agent** is responsible for discovering relevant information about the user's research topic.

It identifies useful web sources and provides them to the next stage of the pipeline.

```text
Research Topic
      ↓
Search Agent
      ↓
Relevant Sources
```

---

## 2. Reader Agent

The **Reader Agent** processes the sources discovered by the Search Agent.

Its responsibility is to extract useful information while filtering out irrelevant webpage content.

```text
Web Sources
     ↓
Reader Agent
     ↓
Extracted Research
```

---

## 3. Writer Agent

The **Writer Agent** takes the information collected during the research phase and converts it into a coherent research report.

It focuses on:

* organizing findings
* combining information from multiple sources
* producing readable explanations
* structuring the final research

---

## 4. Critic Agent

The **Critic Agent** acts as the final quality-control stage.

Instead of immediately returning the Writer Agent's output, the generated research is evaluated for areas such as:

* completeness
* clarity
* structure
* research quality
* missing information
* weaknesses in the generated response

This introduces an additional evaluation layer before the research is presented to the user.

---

# 🔄 Research Pipeline

The complete pipeline follows the following flow:

```python
User Input
    │
    ▼
Search Agent
    │
    ▼
Relevant URLs
    │
    ▼
Reader Agent
    │
    ▼
Extracted Information
    │
    ▼
Writer Chain
    │
    ▼
Research Report
    │
    ▼
Critic Chain
    │
    ▼
Final Research Output
```

The pipeline is coordinated through:

```python
run_research_pipeline(topic)
```

which manages the different research stages and passes information between the agents.

---

# 🛠️ Tech Stack

### AI & Backend

* **Python**
* **LangChain**
* **OpenAI API**
* **Large Language Models**
* **Web Search & Scraping Tools**

### Frontend

* **Streamlit**
* Custom HTML/CSS styling
* Browser-based voice input

### Deployment

* **Streamlit Community Cloud**

---

# 📂 Project Structure

```text
AI-Research-LangChain-System/
│
├── app.py
│
├── agents.py
│
├── pipeline.py
│
├── tools.py
│
├── requirements.txt
│
└── README.md
```

### `app.py`

Contains the Streamlit interface for Orbia AI.

Responsible for:

* accepting user research queries
* voice input
* triggering the research pipeline
* displaying research progress
* presenting generated reports
* PDF downloads

### `pipeline.py`

Acts as the central orchestrator of the multi-agent research system.

It coordinates the:

```text
Search → Read → Write → Critique
```

workflow.

### `agents.py`

Defines and configures the AI agents and LLM chains used throughout the application.

### `tools.py`

Contains external tools used by the agents, including functionality related to web search, webpage retrieval, and information extraction.

### `requirements.txt`

Contains the Python dependencies required to run Orbia AI.

---

# 🚀 Running Orbia AI Locally

## 1. Clone the repository

```bash
git clone <your-github-repository-url>
```

Move into the project directory:

```bash
cd AI-Research-LangChain-System
```

---

## 2. Create a virtual environment

Using Python:

```bash
python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
```

### macOS / Linux

```bash
source .venv/bin/activate
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

If you are using `uv`:

```bash
uv sync
```

or:

```bash
uv pip install -r requirements.txt
```

---

# 🔐 Environment Variables

Orbia AI requires API credentials for the AI models and external research services used by the agents.

Create a `.env` file in the project root:

```text
OPENAI_API_KEY=your_openai_api_key
```

Add any additional API keys required by the search tools used by the project.

> [!IMPORTANT]
> Never commit API keys or your `.env` file to GitHub.

Add the following to `.gitignore`:

```gitignore
.env
.streamlit/secrets.toml
__pycache__/
*.pyc
.venv/
venv/
```

---

# ▶️ Start the Application

Run:

```bash
streamlit run app.py
```

Streamlit will start a local development server and open Orbia AI in your browser.

---

# 💻 Using Orbia AI

### Step 1

Enter a research question into the research field.

For example:

```text
How are AI agents transforming software development?
```

### Step 2

Start the research process by clicking **Start Research** or submitting the query from your keyboard.

You can also use the voice-input functionality to dictate your research topic.

### Step 3

Orbia AI orchestrates the specialized research agents.

```text
Searching
   ↓
Reading
   ↓
Analyzing
   ↓
Writing
   ↓
Critiquing
```

### Step 4

Review the generated research directly inside the application.

### Step 5

Download the generated output as a **PDF** for offline reading or sharing.

---

# 📄 Research Export

Orbia AI allows generated content to be exported as PDF documents.

This makes the research output easier to:

* save locally
* share
* archive
* review offline
* use as the starting point for further research

---

# 🌐 Live Demo

Orbia AI is deployed on Streamlit Community Cloud.

### **[Launch Orbia AI →](https://ai-research-langchain-system-ynzbznevnyevpvyhd8kh2f.streamlit.app/)**

---

# 🎯 Project Goals

Orbia AI was developed to explore how **agentic AI systems** can divide complex tasks between specialized AI agents.

The project demonstrates concepts including:

* Multi-agent AI systems
* Agent orchestration
* LLM application development
* Prompt engineering
* Tool-using AI agents
* Web research automation
* Information extraction
* LLM-based synthesis
* AI output evaluation
* Human-AI interfaces

---

# 🔮 Future Improvements

Potential improvements include:

* [ ] Parallel research agents
* [ ] Dynamic task decomposition
* [ ] Source credibility scoring
* [ ] Inline source citations
* [ ] Research history
* [ ] Persistent conversations
* [ ] Research depth controls
* [ ] Multiple LLM provider support
* [ ] Improved agent memory
* [ ] Automatic query expansion
* [ ] Research planning agent
* [ ] Follow-up research questions
* [ ] Improved PDF formatting
* [ ] Export to Markdown and DOCX
* [ ] Research source visualization

---

# ⚠️ Limitations

Orbia AI uses large language models to analyze and synthesize information. Generated research can occasionally contain inaccuracies, incomplete information, or incorrect interpretations.

For academic, professional, medical, legal, financial, or other high-stakes applications, important claims should always be independently verified against primary sources.

---

# 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

To contribute:

1. Fork the repository
2. Create a new branch

```bash
git checkout -b feature/your-feature
```

3. Commit your changes

```bash
git commit -m "Add new feature"
```

4. Push the branch

```bash
git push origin feature/your-feature
```

5. Open a Pull Request

---

# 📜 License

This project is intended for educational and research purposes.

A specific open-source license can be added depending on how the project is intended to be distributed.

---

# 👩‍💻 Author

Developed by **Sarikonda Bhargavi**

Built as a hands-on exploration of **AI agents, LangChain, LLM orchestration, web research automation, and generative AI application development**.

---

<p align="center">
  <b>Orbia AI</b>
  <br>
  <i>Multi-agent research, orchestrated.</i>
</p>
