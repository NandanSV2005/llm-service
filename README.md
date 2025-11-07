# Hospital AI LLM Service

This project is an end-to-end, AI-powered hospital assistant. It uses a FastAPI server, a Groq LLM, and a SQLAlchemy database to understand user requests and book real appointments.

## ✨ Features

* **Intelligent Intent:** Uses Groq (Llama 3.1) to understand user transcripts.
* **Database Connected:** Queries a local `hospital.db` (SQLite) for real-time data.
* **Full CRUD:** Can read department info and *write* new appointments to the database.
* **Async API:** Built with modern, asynchronous FastAPI.

## 🚀 How to Run

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git](https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git)
    cd YOUR_REPO_NAME
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your environment file:**
    * Copy the example file: `copy .env.example .env` (Windows)
    * Get a free API key from [Groq.com](https://groq.com/).
    * Paste your key into the `.env` file.

5.  **Create and seed the database:**
    ```bash
    python -m app.seed_db
    ```

6.  **Run the server:**
    ```bash
    uvicorn app.main:app --reload --port 8001
    ```

7.  **Test the API:**
    Use a tool like the VS Code REST Client to send `POST` requests from the `test.http` file.