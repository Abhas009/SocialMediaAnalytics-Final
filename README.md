# Social Media Analytics – Final (Python 3.11, FastAPI, React, Docker)
## Setup
1) Edit **backend/.env** with your keys:
```
GEMINI_API_KEY=YOUR_KEY
GEMINI_MODEL=gemini-1.5-flash
MONGO_URI=mongodb+srv://<USER>:<PASS>@<CLUSTER>.mongodb.net/?retryWrites=true&w=majority
DB_NAME=sma
```
2) Run:
```
docker compose up --build
```
3) Open: http://localhost:5173
