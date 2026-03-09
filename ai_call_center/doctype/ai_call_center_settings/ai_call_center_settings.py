# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import frappe
from frappe.model.document import Document


class AICallCenterSettings(Document):
	"""Single doctype for AI Call Center configuration."""

	def onload(self):
		if not self.webhook_url:
			site_url = frappe.utils.get_url()
			self.webhook_url = f"{site_url}/api/method/ai_call_center.api.elevenlabs_callback"
