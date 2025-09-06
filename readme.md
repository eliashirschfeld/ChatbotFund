

### To run the code ### 

# from repo root
docker compose up --build
docker compose down -v   # stop & remove containers/volumes

# backend
cd backend
.\.venv\Scripts\activate      # Windows PowerShell
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# to install requirements for backend:
pip install -r backend/requirements.txt

# Find  at: 
http://localhost:8000/chat/playground/
http://localhost:8000/healthz


# frontend (in another terminal)
cd frontend
npm run dev -- -p 3000