# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import frappe
from frappe.model.document import Document


class AICallQueue(Document):
	"""AI Call Queue document - tracks outbound calls sent to ElevenLabs."""

	def before_insert(self):
		if not self.call_status:
			self.call_status = "Pending"
		if self.attempt_count is None:
			self.attempt_count = 0

	def validate(self):
		if not self.phone_number or not self.customer_name:
			frappe.throw(
				frappe._("Customer Name and Phone Number are required"),
				title=frappe._("Validation Error"),
			)
