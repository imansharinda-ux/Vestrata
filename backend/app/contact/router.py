from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_optional_user
from app.contact.models import ContactMessage
from app.contact.schemas import ContactReceipt, ContactRequest
from app.core.database import get_db

router = APIRouter(prefix="/contact", tags=["contact"])


@router.post("", response_model=ContactReceipt, status_code=status.HTTP_201_CREATED)
def send_message(request: ContactRequest, db: Session = Depends(get_db), user=Depends(get_optional_user)):
    message = ContactMessage(
        user_id=user.id if user else None,
        topic=request.topic,
        full_name=request.full_name.strip(),
        email=request.email.lower(),
        address=(request.address or "").strip() or None,
        message=request.message.strip(),
        send_copy=request.send_copy,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
