import re, uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from .models import AuditLog, Category, Message, Post, Product, User
from .schemas import LoginIn, TokenOut, ProductIn, ProductOut, CategoryIn, CategoryOut, PostIn, PostOut, MessageIn, MessageOut
from .security import verify_password, create_token, get_current_admin

api = APIRouter(prefix="/api")

def slugify(value: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "item"
    return f"{base}-{uuid.uuid4().hex[:6]}"

def audit(db: Session, user: User, action: str, detail: str = ""):
    db.add(AuditLog(user_id=user.id, action=action, detail=detail))

@api.post("/auth/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(func.lower(User.email) == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    return {"access_token": create_token(user)}

@api.get("/products", response_model=list[ProductOut])
def products(db: Session = Depends(get_db), search: str = "", category_id: int | None = None, featured: bool = False):
    query = select(Product).where(Product.available.is_(True))
    if search:
        query = query.where(Product.name.ilike(f"%{search[:80]}%"))
    if category_id:
        query = query.where(Product.category_id == category_id)
    if featured:
        query = query.where(Product.featured.is_(True))
    return list(db.scalars(query.order_by(Product.featured.desc(), Product.created_at.desc())).all())

@api.get("/products/{product_id}", response_model=ProductOut)
def product_detail(product_id: int, db: Session = Depends(get_db)):
    item = db.get(Product, product_id)
    if not item or not item.available:
        raise HTTPException(404, "Product not found")
    return item

@api.get("/categories", response_model=list[CategoryOut])
def categories(db: Session = Depends(get_db)):
    return list(db.scalars(select(Category).order_by(Category.name)).all())

@api.post("/contact", response_model=MessageOut)
def contact(data: MessageIn, db: Session = Depends(get_db)):
    message = Message(**data.model_dump())
    db.add(message); db.commit(); db.refresh(message)
    return message

@api.get("/posts", response_model=list[PostOut])
def public_posts(db: Session = Depends(get_db)):
    return list(db.scalars(select(Post).where(Post.published.is_(True)).order_by(Post.created_at.desc())).all())

@api.get("/admin/summary")
def summary(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    return {"products": db.scalar(select(func.count(Product.id))) or 0, "posts": db.scalar(select(func.count(Post.id))) or 0, "messages": db.scalar(select(func.count(Message.id))) or 0, "new_messages": db.scalar(select(func.count(Message.id)).where(Message.status == "new")) or 0}

@api.get("/admin/products", response_model=list[ProductOut])
def admin_products(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    return list(db.scalars(select(Product).order_by(Product.created_at.desc())).all())

@api.post("/admin/products", response_model=ProductOut)
def create_product(data: ProductIn, db: Session = Depends(get_db), user: User = Depends(get_current_admin)):
    values = data.model_dump(); values["price_kobo"] = round(values.pop("price_naira") * 100); values["slug"] = slugify(values["name"])
    item = Product(**values); db.add(item); audit(db, user, "product.create", item.name); db.commit(); db.refresh(item); return item

@api.put("/admin/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductIn, db: Session = Depends(get_db), user: User = Depends(get_current_admin)):
    item = db.get(Product, product_id)
    if not item: raise HTTPException(404, "Product not found")
    values = data.model_dump(); values["price_kobo"] = round(values.pop("price_naira") * 100)
    for key, value in values.items(): setattr(item, key, value)
    audit(db, user, "product.update", item.name); db.commit(); db.refresh(item); return item

@api.delete("/admin/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_admin)):
    item = db.get(Product, product_id)
    if not item: raise HTTPException(404, "Product not found")
    audit(db, user, "product.delete", item.name); db.delete(item); db.commit(); return {"ok": True}

@api.post("/admin/categories", response_model=CategoryOut)
def create_category(data: CategoryIn, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    slug = slugify(data.name); item = Category(name=data.name, slug=slug); db.add(item); db.commit(); db.refresh(item); return item

@api.get("/admin/posts", response_model=list[PostOut])
def admin_posts(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    return list(db.scalars(select(Post).order_by(Post.created_at.desc())).all())

@api.post("/admin/posts", response_model=PostOut)
def create_post(data: PostIn, db: Session = Depends(get_db), user: User = Depends(get_current_admin)):
    item = Post(**data.model_dump()); db.add(item); audit(db, user, "post.create", item.title); db.commit(); db.refresh(item); return item

@api.put("/admin/posts/{post_id}", response_model=PostOut)
def update_post(post_id: int, data: PostIn, db: Session = Depends(get_db), user: User = Depends(get_current_admin)):
    item = db.get(Post, post_id)
    if not item: raise HTTPException(404, "Post not found")
    for key, value in data.model_dump().items(): setattr(item, key, value)
    audit(db, user, "post.update", item.title); db.commit(); db.refresh(item); return item

@api.delete("/admin/posts/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_admin)):
    item = db.get(Post, post_id)
    if not item: raise HTTPException(404, "Post not found")
    audit(db, user, "post.delete", item.title); db.delete(item); db.commit(); return {"ok": True}

@api.get("/admin/messages", response_model=list[MessageOut])
def admin_messages(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    return list(db.scalars(select(Message).order_by(Message.created_at.desc())).all())

@api.patch("/admin/messages/{message_id}/status")
def update_message_status(message_id: int, status: str, db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    if status not in {"new", "read", "resolved"}: raise HTTPException(400, "Invalid status")
    item = db.get(Message, message_id)
    if not item: raise HTTPException(404, "Message not found")
    item.status = status; db.commit(); return {"ok": True}

@api.post("/admin/upload")
async def upload_image(file: UploadFile = File(...), _: User = Depends(get_current_admin)):
    allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    if file.content_type not in allowed: raise HTTPException(415, "Upload a JPG, PNG or WebP image")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024: raise HTTPException(413, "Image is too large")
    folder = Path(settings.upload_dir); folder.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{allowed[file.content_type]}"; (folder / name).write_bytes(content)
    return {"url": f"/uploads/{name}"}
