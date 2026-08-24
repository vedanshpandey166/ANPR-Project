# Setup Instructions for ANPR Project

Follow these steps to get the project running on a new computer.

## 1. Install Python
Ensure you have Python 3.9 or higher installed.

## 2. Extract and Set Up Environment
1. Extract the zip file.
2. Open a terminal in the project folder.
3. (Optional but recommended) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

## 3. Install Dependencies
Run the following command to install all necessary libraries:
```bash
pip install -r requirements.txt
```

## 4. Configure Environment Variables
1. Copy `.env.example` to a new file named `.env`.
2. Open `.env` and fill in your API keys:
   - **Groq API Key**: Needed for the plate detection.
   - **Mailjet Keys**: Needed for sending verification emails and approval requests.
   - **SECRET_KEY**: Set this to any long random string.

## 5. Initialize the Database (If first time)
If you are not using the provided `instance/anpr.db`, you can initialize a fresh one:
```bash
python init_db.py
python init_parking_slots.py
```

## 6. Run the Application
Start the Flask server:
```bash
python run.py
```
The app will be available at `http://127.0.0.1:5000`.

## 7. Public Access (Optional)
To access the app from another device or allow drivers to click email links:
1. Run the Serveo tunnel:
   ```bash
   ssh -R 80:127.0.0.1:5000 serveo.net
   ```
2. Note the public URL provided (e.g., `https://xxxx.serveo.net`).
3. Update `BASE_URL` in your `.env` file with this URL and restart the app.
