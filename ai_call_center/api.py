# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import logging

import frappe
from frappe import _

logger = logging.getLogger(__name__)


def _get_webhook_secret_from_request():
	"""Get webhook secret from header X-Webhook-Secret or Authorization: Bearer <secret>."""
	secret = frappe.request.headers.get("X-Webhook-Secret")
	if secret:
		return secret
	auth = frappe.request.headers.get("Authorization") or ""
	if auth.lower().startswith("bearer "):
		return auth[7:].strip()
	return None


@frappe.whitelist(allow_guest=True)
def elevenlabs_callback():
	"""
	Public webhook endpoint for ElevenLabs to send call result.
	Expects JSON body: lead_id, call_status, call_duration, transcript, recording_url, etc.
	If Webhook Secret is set in AI Call Center Settings, request must send it in
	X-Webhook-Secret header or Authorization: Bearer <secret>.
	"""
	frappe.set_user("Administrator")

	# Optional secret verification
	try:
		configured_secret = frappe.db.get_single_value("AI Call Center Settings", "webhook_secret")
	except Exception:
		configured_secret = None
	if configured_secret:
		request_secret = _get_webhook_secret_from_request()
		if not request_secret or request_secret != configured_secret:
			logger.warning("elevenlabs_callback: missing or invalid webhook secret")
			return {"ok": False, "error": "Unauthorized"}

	try:
		# Support both form and JSON
		if frappe.request.content_type and "application/json" in frappe.request.content_type:
			data = frappe.parse_json(frappe.request.get_data(as_text=True) or "{}")
		else:
			data = frappe.form_dict or {}
	except Exception as e:
		logger.exception("elevenlabs_callback: failed to parse request")
		return {"ok": False, "error": str(e)}

	lead_id = data.get("lead_id")
	if not lead_id:
		logger.warning("elevenlabs_callback: missing lead_id")
		return {"ok": False, "error": "lead_id is required"}

	if not frappe.db.exists("AI Call Queue", lead_id):
		logger.warning("elevenlabs_callback: AI Call Queue %s not found", lead_id)
		return {"ok": False, "error": "Record not found"}

	doc = frappe.get_doc("AI Call Queue", lead_id)

	# Map incoming status to our Select options (capitalize for consistency)
	raw_status = (data.get("call_status") or "").strip().lower()
	status_map = {
		"approved": "Approved",
		"rejected": "Rejected",
		"no_answer": "No Answer",
		"no answer": "No Answer",
		"failed": "Failed",
		"calling": "Calling",
		"pending": "Pending",
	}
	call_status = status_map.get(raw_status)
	if not call_status:
		call_status = "Failed"

	update_dict = {
		"call_status": call_status,
		"transcript": data.get("transcript") or doc.transcript or "",
		"response_payload": data if isinstance(data, dict) else (doc.response_payload or {}),
	}
	if data.get("call_id"):
		update_dict["call_id"] = str(data.get("call_id"))

	for key, value in update_dict.items():
		setattr(doc, key, value)

	doc.flags.ignore_permissions = True
	doc.save()
	frappe.db.commit()

	logger.info("Updated AI Call Queue %s from webhook: status=%s", lead_id, call_status)

	# Auto trigger next pending call
	try:
		from ai_call_center.utils import trigger_next_call

		trigger_next_call()
	except Exception as e:
		logger.exception("trigger_next_call after webhook failed: %s", e)

	return {"ok": True, "lead_id": lead_id, "call_status": call_status}
