# AI Trip Planner Backend

## Setup

1.  **Create Virtual Environment** (if not exists):
    ```powershell
    python -m venv venv
    ```

2.  **Activate Virtual Environment**:
    -   **Windows (PowerShell)**:
        ```powershell
        .\venv\Scripts\Activate
        ```
    -   **Mac/Linux**:
        ```bash
        source venv/bin/activate
        ```

3.  **Install Dependencies**:
    ```powershell
    pip install -r requirements.txt
    ```

## Running the Server

Once the virtual environment is activated:

```powershell
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.
