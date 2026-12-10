from fastapi import APIRouter
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import Depends
from .database import get_db
from .models import Product
from .config import settings

router = APIRouter(prefix="/api/assistant", tags=["assistant"])
class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=1500)

@router.post("/chat")
def chat(data: ChatIn, db: Session = Depends(get_db)):
    products = list(db.scalars(select(Product).where(Product.available.is_(True)).limit(30)).all())
    catalogue = "\n".join(f"- {p.name}: ₦{p.price_kobo / 100:,.0f}. {p.description[:180]}" for p in products) or "No products are listed yet."
    if settings.openai_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are Totality Bakery's customer assistant. Answer only using the catalogue below for product availability and prices. If information is missing, say the customer should contact the bakery on WhatsApp. Do not invent delivery promises or accept payments. Catalogue:\n" + catalogue},
                    {"role": "user", "content": data.message},
                ],
                max_tokens=220,
            )
            return {"reply": response.choices[0].message.content or "Please contact us on WhatsApp for help."}
        except Exception:
            pass
    lower = data.message.lower()
    if any(word in lower for word in ["price", "product", "cake", "bread", "available", "menu"]):
        return {"reply": "Here is our current catalogue:\n" + catalogue + "\nFor a custom request, contact us on WhatsApp."}
    return {"reply": "Welcome to Totality Bakery. I can help with products and prices. Ask me about our catalogue, or contact our team on WhatsApp for custom orders."}
