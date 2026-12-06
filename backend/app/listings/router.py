from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.core.database import get_db
from app.listings.models import Listing, SavedProperty
from app.listings.schemas import ListingSort, SavedCount, SavedPropertyOut, SavePropertyRequest
from app.listings.service import analyze_listing, build_saved_property

router = APIRouter(prefix="/listings", tags=["listings"])
saved_router = APIRouter(prefix="/saved", tags=["saved properties"])

SORTERS = {
    "score": (lambda listing: -listing["score"]),
    "price": (lambda listing: listing["price"]),
    "newest": (lambda listing: listing["daysListed"]),
}


@router.get("")
def list_listings(
    market: str = Query("all", max_length=3),
    max_price: int = Query(0, ge=0, alias="maxPrice"),
    sort: ListingSort = "score",
    db: Session = Depends(get_db),
):
    query = select(Listing)
    if market != "all":
        query = query.where(Listing.state_code == market.upper())
    if max_price:
        query = query.where(Listing.price <= max_price)
    rows = db.scalars(query).all()

    today = date.today()
    listings = sorted((analyze_listing(row, today) for row in rows), key=SORTERS[sort])
    last_updated = db.scalar(select(func.max(Listing.updated_at)))
    return {"listings": listings, "lastUpdated": last_updated}


@saved_router.get("", response_model=list[SavedPropertyOut])
def list_saved(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = select(SavedProperty).where(SavedProperty.user_id == user.id).order_by(SavedProperty.created_at.desc())
    return db.scalars(query).all()


@saved_router.get("/count", response_model=SavedCount)
def count_saved(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    count = db.scalar(select(func.count()).select_from(SavedProperty).where(SavedProperty.user_id == user.id))
    return SavedCount(count=count)


@saved_router.post("", response_model=SavedPropertyOut, status_code=status.HTTP_201_CREATED)
def save_property(request: SavePropertyRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    count = db.scalar(select(func.count()).select_from(SavedProperty).where(SavedProperty.user_id == user.id))
    saved = SavedProperty(**build_saved_property(request, user.id, count))
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


@saved_router.delete("/{saved_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_saved(saved_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    saved = db.get(SavedProperty, saved_id)
    if saved is None or saved.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Saved property not found.")
    db.delete(saved)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
