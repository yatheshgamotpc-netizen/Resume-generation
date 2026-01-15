# Resume Generator Chatbot

A professional, offline-first AI chatbot for generating ATS-friendly resumes.

## Features
- **Conversational Interface**: Build resumes by chatting.
- **ATS-Friendly**: Standardized DOCX output.
- **Smart Recommendations**: Job role and course suggestions based on skills.
- **Admin Dashboard**: Analytics for placement cells.

## Setup Instructions

1.  **Install Users**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Initialize Database**:
    ```bash
    flask init-db
    ```

3.  **Run Application**:
    ```bash
    flask run
    ```
    Access the app at `http://127.0.0.1:5000`.

## Tech Stack
-   **Backend**: Python, Flask, SQLAlchemy
-   **Frontend**: HTML5, CSS3, JavaScript
-   **Database**: SQLite (Default) / MySQL (Configurable)
