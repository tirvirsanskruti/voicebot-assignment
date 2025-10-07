# Voicebot Assignment

This is a simple voice-style bot service with a mock CRM backend.

## Setup

1. Clone the repository:

git clone https://github.com/tirvirsanskruti/voicebot-assignment.git
cd voicebot-assignment

2. Create a virtual environment (optional but recommended):

python -m venv venv

3. Activate the virtual environment:

- Windows PowerShell:
  venv\Scripts\Activate.ps1

- Windows CMD:
  venv\Scripts\activate.bat

- Linux/Mac:
  source venv/bin/activate

> ⚠️ If activation fails in PowerShell, you may need to allow script execution:
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

4. Install dependencies:

pip install -r requirements.txt

## Running the App

1. Start the mock CRM:

uvicorn mock_crm:app --host 0.0.0.0 --port 8001 --reload

2. In a new terminal, start the main bot service:

uvicorn app:app --host 0.0.0.0 --port 8000 --reload

3. Test API endpoints (e.g., POST `/bot/handle`) using Postman or curl.

## Notes

- Ensure Python 3.10+ is installed.
- The virtual environment is excluded from Git using `.gitignore`.
- All dependencies are listed in `requirements.txt`.
