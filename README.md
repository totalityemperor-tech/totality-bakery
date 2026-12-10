# Totality Bakery

A warm, elegant bakery storefront with a FastAPI backend and an admin dashboard.

## What's included
- Responsive React storefront with product catalogue, category filters, search, contact details and WhatsApp order links.
- Admin dashboard for products, posts and customer enquiries.
- FastAPI backend with SQLite by default and PostgreSQL support through `DATABASE_URL`.
- JWT authentication, hashed admin passwords, image uploads, basic audit logging.
- AI assistant integration hook. Add an OpenAI-compatible API key on the server to enable live AI responses; without a key, the assistant uses safe catalogue-aware fallback replies.
- No payment processing in this version.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
# Set ADMIN_EMAIL and ADMIN_PASSWORD in .env before first run
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

### Frontend
```bash
cd frontend
npm install
npm run dev
```

The frontend uses `/api` as its API base. During development Vite proxies `/api` to `http://127.0.0.1:8000`. For deployment, set `VITE_API_URL` to the deployed backend URL (for example `https://your-api.example.com`).

## First admin account
On first backend startup, an administrator is created from `ADMIN_EMAIL` and `ADMIN_PASSWORD`. Change the example values before deploying. Never publish `.env` or expose your secret keys.

## Production notes
- Use PostgreSQL by setting `DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`.
- Set a long random `SECRET_KEY`.
- Set `CORS_ORIGINS` to your exact frontend domain(s), comma-separated.
- Use persistent object storage for uploaded images when deploying to serverless hosting. The included local upload directory is suitable for local development or a persistent server volume.
- Add HTTPS, backups, rate limiting and an email delivery provider before treating this as a live commercial service.
- AI actions never delete or modify catalogue data. Admin CRUD remains behind authenticated routes and destructive actions require direct admin interaction.

## Deploy
The repository includes `render.yaml` as a starting point for a Render deployment. Configure the environment variables in the hosting dashboard and use a persistent disk for `backend/uploads`, or switch uploads to object storage.
