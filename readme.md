

### To run the code ### 

# from repo root
docker compose up --build
docker compose down -v   # stop & remove containers/volumes


# backend
cd backend
.\.venv\Scripts\activate      # Windows PowerShell
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# frontend (in another terminal)
cd frontend
npm run dev -- -p 3000