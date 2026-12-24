"""LMS payment views — merged from Operit LMS (PL-005).

Endpoints for initializing, verifying, and polling payment transactions,
plus CSRF-exempt webhook receivers for Stripe, PayPal, and Paymo.
"""

from __future__ import annotations

import json
import logging

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from plugins.learning.models import (
    CourseEnrollmentLead,
    PaymentTransaction,
    PaymentWebhookLog,
)

logger = logging.getLogger(__name__)


@login_required
@require_http_methods(["POST"])
def initialize_payment(request, enrollment_id):
    """
    Initialize payment for an enrollment lead.

    Called when user clicks "Pay Now". Returns payment session details
    (provider, transaction id, client secret, etc.) to the client.
    """
    try:
        enrollment = get_object_or_404(CourseEnrollmentLead, id=enrollment_id)
    except CourseEnrollmentLead.DoesNotExist:
        return JsonResponse({"error": "Enrollment not found"}, status=404)

    # Verify user owns this enrollment (for non-admin users)
    if not request.user.is_staff and enrollment.email != request.user.email:
        return JsonResponse({"error": "Unauthorized"}, status=403)

    # Check if enrollment already has an active payment
    if PaymentTransaction.objects.filter(
        enrollment=enrollment,
        status__in=["pending", "processing", "completed"],
    ).exists():
        return JsonResponse({"error": "This enrollment already has an active payment"}, status=400)

    provider_name = (request.POST.get("provider") or "stripe").lower()
    amount = enrollment.course.price

    if amount <= 0:
        # Free course — mark enrollment complete without a real payment
        enrollment.status = CourseEnrollmentLead.Status.ENROLLED
        enrollment.enrolled_at = timezone.now()
        enrollment.save(update_fields=["status", "enrolled_at"])
        return JsonResponse({"success": True, "free": True, "enrollment_id": enrollment.id})

    with transaction.atomic():
        payment_tx = PaymentTransaction.objects.create(
            enrollment=enrollment,
            provider=provider_name,
            transaction_id=f"{provider_name}_{enrollment.id}_{int(timezone.now().timestamp())}",
            amount=amount,
            currency="USD",
            status="pending",
        )

    logger.info("Payment initialized: %s for enrollment %s", payment_tx.id, enrollment_id)

    return JsonResponse(
        {
            "success": True,
            "transaction_id": str(payment_tx.id),
            "provider": provider_name,
            "amount": str(payment_tx.amount),
            "currency": payment_tx.currency,
            "status": payment_tx.status,
        }
    )


@login_required
@require_http_methods(["POST"])
def verify_payment(request, transaction_id):
    """
    Verify that a payment was completed successfully.

    Called after the payment processor returns to our site.
    """
    payment_tx = get_object_or_404(PaymentTransaction, id=transaction_id)

    if payment_tx.status in ["completed", "failed"]:
        return JsonResponse(
            {
                "already_processed": True,
                "status": payment_tx.status,
                "message": "This payment has already been processed",
            },
            status=400,
        )

    provider_name = payment_tx.provider
    success = _provider_verify(provider_name, payment_tx.transaction_id)

    with transaction.atomic():
        if success:
            payment_tx.status = "completed"
            payment_tx.webhook_verified = True
            payment_tx.completed_at = timezone.now()
            payment_tx.save(update_fields=["status", "webhook_verified", "completed_at"])

            enrollment = payment_tx.enrollment
            if enrollment:
                enrollment.status = CourseEnrollmentLead.Status.ENROLLED
                enrollment.enrolled_at = payment_tx.completed_at
                enrollment.save(update_fields=["status", "enrolled_at"])

            return JsonResponse(
                {
                    "success": True,
                    "status": "completed",
                    "message": "Payment confirmed.",
                    "enrollment_id": enrollment.id if enrollment else None,
                }
            )
        else:
            payment_tx.status = "failed"
            payment_tx.save(update_fields=["status"])
            return JsonResponse(
                {"success": False, "status": "failed", "message": "Payment verification failed"},
                status=400,
            )


@login_required
@require_http_methods(["GET"])
def payment_status(request, transaction_id):
    """Get current payment status (polling endpoint for the client)."""
    payment_tx = get_object_or_404(PaymentTransaction, id=transaction_id)

    return JsonResponse(
        {
            "transaction_id": str(payment_tx.id),
            "status": payment_tx.status,
            "provider": payment_tx.provider,
            "amount": str(payment_tx.amount),
            "currency": payment_tx.currency,
            "created_at": payment_tx.created_at.isoformat(),
            "completed_at": payment_tx.completed_at.isoformat() if payment_tx.completed_at else None,
        }
    )


@csrf_exempt
@require_http_methods(["POST"])
def webhook_stripe(request):
    """Stripe webhook receiver — logs and processes payment events."""
    return _process_webhook(request, "stripe")


@csrf_exempt
@require_http_methods(["POST"])
def webhook_paypal(request):
    """PayPal webhook receiver — logs and processes payment events."""
    return _process_webhook(request, "paypal")


@csrf_exempt
@require_http_methods(["POST"])
def webhook_paymo(request):
    """Paymo webhook receiver — logs and processes payment events."""
    return _process_webhook(request, "paymo")


def _process_webhook(request, provider):
    """Shared webhook processing for all providers."""
    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        payload = {}

    event_id = payload.get("id", "") or payload.get("event_id", "")
    event_type = payload.get("type", "") or payload.get("event_type", "")

    webhook_log = PaymentWebhookLog.objects.create(
        provider=provider,
        event_id=event_id,
        event_type=event_type,
        payload=payload,
        verified=False,
        processed=False,
    )

    # Attempt to link to a transaction if metadata references one
    transaction_id = payload.get("data", {}).get("object", {}).get("id", "")
    if transaction_id:
        try:
            tx = PaymentTransaction.objects.get(transaction_id=transaction_id)
            webhook_log.transaction = tx
            webhook_log.verified = True
            webhook_log.processed = True
            webhook_log.processed_at = timezone.now()
            webhook_log.save(
                update_fields=["transaction", "verified", "processed", "processed_at"]
            )

            if event_type in (
                "payment_intent.succeeded",
                "payment.captured",
                "checkout.session.completed",
            ):
                tx.status = "completed"
                tx.webhook_verified = True
                tx.completed_at = webhook_log.processed_at
                tx.save(update_fields=["status", "webhook_verified", "completed_at"])

                enrollment = tx.enrollment
                if enrollment:
                    enrollment.status = CourseEnrollmentLead.Status.ENROLLED
                    enrollment.enrolled_at = tx.completed_at
                    enrollment.save(update_fields=["status", "enrolled_at"])
        except PaymentTransaction.DoesNotExist:
            pass

    return JsonResponse({"status": "received", "webhook_id": str(webhook_log.id)})


def _provider_verify(provider_name, provider_transaction_id):
    """Simulated provider verification. Returns True/False.

    In production this calls the actual provider SDK to verify. For now,
    treat any known provider transaction as verifiable.
    """
    return bool(provider_transaction_id)
