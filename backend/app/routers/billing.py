import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.subscription import Subscription
from app.schemas.billing import (
    SubscriptionResponse,
    CheckoutSessionResponse,
    DevActivatePremiumRequest,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_or_create_subscription(db: Session, user_id: int) -> Subscription:
    subscription = db.query(Subscription).filter(Subscription.user_id == user_id).first()
    if subscription:
        return subscription

    subscription = Subscription(user_id=user_id, plan="free", status="inactive")
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    return subscription


@router.get("/subscription", response_model=SubscriptionResponse)
def get_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    subscription = _get_or_create_subscription(db, current_user.id)
    return SubscriptionResponse(
        plan=subscription.plan,
        status=subscription.status,
        is_premium=subscription.is_premium,
        current_period_end=subscription.current_period_end,
    )


@router.post("/checkout-session", response_model=CheckoutSessionResponse)
def create_checkout_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_PRICE_ID_PREMIUM:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Stripe is not configured. Add STRIPE_SECRET_KEY and STRIPE_PRICE_ID_PREMIUM."
        )

    try:
        import stripe

        stripe.api_key = settings.STRIPE_SECRET_KEY
        subscription = _get_or_create_subscription(db, current_user.id)

        customer_id = subscription.stripe_customer_id
        if not customer_id:
            customer = stripe.Customer.create(
                email=current_user.email,
                metadata={"user_id": str(current_user.id)},
            )
            customer_id = customer.id
            subscription.stripe_customer_id = customer_id
            db.commit()

        session = stripe.checkout.Session.create(
            mode="subscription",
            customer=customer_id,
            line_items=[{"price": settings.STRIPE_PRICE_ID_PREMIUM, "quantity": 1}],
            success_url=f"{settings.FRONTEND_URL}/profile?billing=success",
            cancel_url=f"{settings.FRONTEND_URL}/profile?billing=cancel",
            metadata={"user_id": str(current_user.id)},
        )

        return CheckoutSessionResponse(checkout_url=session.url)

    except ImportError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stripe SDK is missing. Install stripe package."
        )
    except Exception as exc:
        logger.error("Stripe checkout session error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create checkout session"
        )


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Stripe webhook is not configured"
        )

    try:
        import stripe

        stripe.api_key = settings.STRIPE_SECRET_KEY
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature")
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)

        event_type = event.get("type")
        data_object = event.get("data", {}).get("object", {})

        if event_type in {"checkout.session.completed", "customer.subscription.updated", "customer.subscription.created"}:
            customer_id = data_object.get("customer")
            subscription_id = data_object.get("subscription") or data_object.get("id")

            record = db.query(Subscription).filter(Subscription.stripe_customer_id == customer_id).first()
            if record:
                record.plan = "premium"
                record.status = "active"
                record.stripe_subscription_id = subscription_id
                record.updated_at = datetime.now(timezone.utc)
                db.commit()

        elif event_type in {"customer.subscription.deleted", "invoice.payment_failed"}:
            customer_id = data_object.get("customer")
            record = db.query(Subscription).filter(Subscription.stripe_customer_id == customer_id).first()
            if record:
                record.plan = "free"
                record.status = "canceled"
                record.updated_at = datetime.now(timezone.utc)
                db.commit()

        return {"received": True}

    except Exception as exc:
        logger.error("Stripe webhook error: %s", exc)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid webhook")


@router.post("/dev/activate-premium", response_model=SubscriptionResponse)
def dev_activate_premium(
    payload: DevActivatePremiumRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if settings.ENVIRONMENT == "production":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Disabled in production")

    subscription = _get_or_create_subscription(db, current_user.id)
    subscription.plan = "premium" if payload.enabled else "free"
    subscription.status = "active" if payload.enabled else "inactive"
    subscription.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(subscription)

    return SubscriptionResponse(
        plan=subscription.plan,
        status=subscription.status,
        is_premium=subscription.is_premium,
        current_period_end=subscription.current_period_end,
    )
