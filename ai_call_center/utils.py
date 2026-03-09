# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import logging

import frappe
import requests

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
ELEVENLABS_OUTBOUND_URL = "https://api.elevenlabs.io/outbound-call"


def get_elevenlabs_api_key():
	"""Get ElevenLabs API key from Frappe site config or DocType."""
	key = frappe.db.get_single_value("AI Call Center Settings", "api_key")
	if key:
		return key
	return frappe.conf.get("elevenlabs_api_key") or ""


@frappe.whitelist()
def send_to_elevenlabs(doc_name: str | None = None, doc=None) -> str | None:
	"""
	Send a single AI Call Queue record to ElevenLabs outbound API.
	Called by scheduler or manually. Returns message string on error, None on success.
	"""
	if doc is None and doc_name:
		doc = frappe.get_doc("AI Call Queue", doc_name)
	elif doc is None:
		return "No document provided"

	if doc.call_status not in ("Pending", "Failed"):
		return f"Document {doc.name} is not in Pending/Failed status (current: {doc.call_status})"

	if doc.attempt_count >= MAX_ATTEMPTS:
		frappe.db.set_value(
			"AI Call Queue",
			doc.name,
			{"call_status": "Failed", "attempt_count": doc.attempt_count},
			update_modified=False,
		)
		frappe.db.commit()
		logger.warning("AI Call Queue %s exceeded max attempts (%s)", doc.name, MAX_ATTEMPTS)
		return f"Max attempts ({MAX_ATTEMPTS}) exceeded for {doc.name}"

	api_key = get_elevenlabs_api_key()
	if not api_key:
		logger.error("ElevenLabs API key not configured")
		return "ElevenLabs API key not configured. Set in AI Call Center Settings or site_config."

	payload = {
		"phone": doc.phone_number,
		"customer_name": doc.customer_name,
		"lead_id": doc.name,
	}
	headers = {
		"Content-Type": "application/json",
		"xi-api-key": api_key,
	}

	try:
		response = requests.post(
			ELEVENLABS_OUTBOUND_URL,
			json=payload,
			headers=headers,
			timeout=30,
		)
		response.raise_for_status()
	except requests.RequestException as e:
		logger.exception("ElevenLabs API request failed for %s: %s", doc.name, str(e))
		frappe.db.set_value(
			"AI Call Queue",
			doc.name,
			{
				"attempt_count": doc.attempt_count + 1,
				"call_status": "Failed",
			},
			update_modified=False,
		)
		frappe.db.commit()
		return f"API request failed: {str(e)}"

	# Mark as sent and set status to Calling
	frappe.db.set_value(
		"AI Call Queue",
		doc.name,
		{
			"call_status": "Calling",
			"sent_to_ai": 1,
			"attempt_count": doc.attempt_count + 1,
		},
		update_modified=False,
	)
	frappe.db.commit()
	logger.info("Sent AI Call Queue %s to ElevenLabs", doc.name)
	return None


def process_call_queue() -> None:
	"""
	Process pending AI Call Queue records: find Pending (or retry Failed with attempts < 3),
	send one at a time to ElevenLabs. Only one "Calling" at a time; then process next after callback.
	"""
	# If there is already a call in "Calling" state, do not start another (avoid parallel outbound)
	calling = frappe.db.count("AI Call Queue", {"call_status": "Calling"})
	if calling and calling > 0:
		logger.info("Skipping queue process: call already in progress")
		return

	# Get next Pending or Failed (attempt_count < MAX_ATTEMPTS) by creation order
	next_doc = frappe.db.sql(
		"""
		SELECT name FROM `tabAI Call Queue`
		WHERE call_status IN ('Pending', 'Failed')
		AND attempt_count < %s
		ORDER BY creation ASC
		LIMIT 1
		""",
		(MAX_ATTEMPTS,),
		as_dict=True,
	)
	if not next_doc:
		return

	name = next_doc[0].get("name")
	if not name:
		return

	doc = frappe.get_doc("AI Call Queue", name)
	err = send_to_elevenlabs(doc=doc)
	if err:
		logger.warning("process_call_queue: %s", err)


def trigger_next_call() -> None:
	"""After webhook updates a record, trigger the next pending call (same as process_call_queue)."""
	process_call_queue()
