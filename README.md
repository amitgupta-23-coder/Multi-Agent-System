# Multi-Agent Research System 🤖

An AI-powered multi-agent research system built using **LangChain and Groq**. It uses AI agents, web search, and web scraping to automate research, gather information, and extract useful content from online sources.

## 🚀 Features

- **Multi-Agent Architecture:** Multiple AI agents working together to perform research tasks.
- **Groq LLM Integration:** Uses Groq's LLM for intelligent reasoning and responses.
- **ReAct Agent:** Combines reasoning and action to decide which tools to use.
- **Web Search:** Integrates Tavily Search API to retrieve relevant web information.
- **Web Scraping:** Uses BeautifulSoup to extract content from web pages.
- **Custom Tools:** Builds custom tools for information gathering and processing.
- **LangChain:** Uses LangChain components and workflows to orchestrate agent operations.

## 🛠️ Tech Stack

- Python
- LangChain
- Groq
- Tavily Search API
- BeautifulSoup
- Requests
- LCEL / Runnables

## 📁 Project Structure

```text
Multi-Agent-System/
│
├── tools.py
├── main.py
├── .env
├── .gitignore
└── README.md
```

*Note: Update the structure according to your actual project files.*

## ⚙️ Installation & Setup

**1. Clone the repository**

```bash
git clone YOUR_REPOSITORY_URL
cd Multi-Agent-System
```

**2. Create a virtual environment**

```bash
uv venv
```

**3. Activate the environment (Windows)**

```bash
.venv\Scripts\activate
```

**4. Install dependencies**

```bash
uv sync
```

**5. Configure environment variables**

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

**6. Run the project**

Run your main Python entry-point file.

## 🔑 API Keys Required

- [Groq API](https://console.groq.com/)
- [Tavily API](https://tavily.com/)

## 🎯 Learning Objectives

This project explores:

- Multi-agent AI systems
- ReAct agent architecture
- Tool calling and integration
- Web search and web scraping
- LangChain agent workflows
- LLM-powered research automation

## 👨‍💻 Author

**Amit Gupta**

- GitHub: [amitgupta-23-coder](https://github.com/amitgupta-23-coder)
- LinkedIn: [amit-gupta](https://www.linkedin.com/in/amit-gupta-821202376/)

---

⭐ If you find this project interesting, consider giving it a star!