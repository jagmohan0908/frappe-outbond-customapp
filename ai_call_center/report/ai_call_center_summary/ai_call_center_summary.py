# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import frappe
from frappe import _


def execute(filters=None):
	"""Dashboard report: Total Calls, Approved, Rejected, No Answer, Pending, Conversion Rate."""
	columns = [
		_("Metric") + "::200",
		_("Value") + "::120",
	]
	statuses = ["Pending", "Calling", "Approved", "Rejected", "No Answer", "Failed"]
	counts = {}
	total = 0
	for status in statuses:
		count = frappe.db.count("AI Call Queue", {"call_status": status})
		counts[status] = count
		total += count

	approved = counts.get("Approved", 0)
	conversion_rate = (approved / total * 100) if total else 0

	result = [
		[_("Total Calls"), total],
		[_("Approved"), approved],
		[_("Rejected"), counts.get("Rejected", 0)],
		[_("No Answer"), counts.get("No Answer", 0)],
		[_("Pending"), counts.get("Pending", 0)],
		[_("Calling"), counts.get("Calling", 0)],
		[_("Failed"), counts.get("Failed", 0)],
		[_("Conversion Rate (%)"), f"{conversion_rate:.1f}"],
	]
	return columns, result
