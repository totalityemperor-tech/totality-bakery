from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from .config import settings
from .database import Base, engine, SessionLocal
from .models import User, Category, Product
from .security import hash_password
from .routers import api
from .ai import router as ai_router

app = FastAPI(title=settings.app_name, version="1.0.0", description="Totality Bakery storefront and management API")
origins = [item.strip() for item in settings.cors_origins.split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.email == settings.admin_email.lower()))
        if not admin:
            db.add(User(email=settings.admin_email.lower(), password_hash=hash_password(settings.admin_password), role="admin"))
        if not db.scalar(select(Category).limit(1)):
            for name in ["Cakes", "Pastries", "Bread", "Cookies"]:
                import re
                db.add(Category(name=name, slug=re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")))
            db.commit()
        if not db.scalar(select(Product).limit(1)):
            category_map = {item.name: item.id for item in db.scalars(select(Category)).all()}
            samples = [
                ("Classic Celebration Cake", "Soft vanilla sponge, silky buttercream and a little celebration in every slice.", 18500, "Cakes", "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=85", True),
                ("Golden Butter Croissants", "Flaky, buttery layers baked until beautifully golden.", 4500, "Pastries", "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=85", True),
                ("Chocolate Fudge Cake", "Deep chocolate sponge finished with a smooth fudge frosting.", 22000, "Cakes", "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=900&q=85", True),
                ("Fresh Country Loaf", "A comforting everyday loaf with a tender centre and crisp crust.", 6000, "Bread", "https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85", False),
                ("Vanilla Shortbread", "Delicate, buttery biscuits made for slow afternoons.", 3500, "Cookies", "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?auto=format&fit=crop&w=900&q=85", False),
                ("Cinnamon Morning Rolls", "Soft swirls of cinnamon, brown sugar and gentle spice.", 7000, "Pastries", "https://images.unsplash.com/photo-1509365465985-25d11c17e812?auto=format&fit=crop&w=900&q=85", False),
            ]
            import re
            for name, description, price, category, image, featured in samples:
                slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
                db.add(Product(name=name, slug=slug, description=description, price_kobo=price * 100, category_id=category_map.get(category), image_url=image, available=True, featured=featured))
        db.commit()

@app.get("/")
def root():
    return {"name": "Totality Bakery API", "status": "running", "docs": "/docs"}

@app.get("/api/health")
def health():
    return {"status": "healthy"}

app.include_router(api)
app.include_router(ai_router)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")
