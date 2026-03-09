# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import os

import frappe
from frappe.modules.import_file import import_file_by_path


def after_install():
	"""Sync DocTypes and Report from app JSON files into the database."""
	sync_doctypes_and_report()


def sync_doctypes_and_report():
	"""Load AI Call Center DocTypes and Report from files (creates/updates in DB)."""
	# Ensure Module Def "Call Center" exists so module_app is populated
	if not frappe.db.exists("Module Def", "Call Center"):
		frappe.get_doc(
			{"doctype": "Module Def", "module_name": "Call Center", "app_name": "ai_call_center"}
		).insert(ignore_permissions=True)
		frappe.db.commit()
		frappe.cache.delete_value("module_app")

	# Module "Call Center" lives under call_center/ in the app package
	app_dir = os.path.dirname(os.path.abspath(__file__))
	module_dir = os.path.join(app_dir, "call_center")
	docs_to_sync = [
		("doctype", "ai_call_queue"),
		("doctype", "ai_call_center_settings"),
		("report", "ai_call_center_summary"),
	]
	for dt, dn in docs_to_sync:
		path = os.path.join(module_dir, dt, dn, f"{dn}.json")
		if not os.path.exists(path):
			frappe.log_error(
				title=f"AI Call Center: sync {dt} {dn}",
				message=f"File not found: {path}",
			)
			raise FileNotFoundError(f"AI Call Center: {path} not found")
		try:
			import_file_by_path(path, force=True)
			frappe.db.commit()
		except Exception as e:
			frappe.log_error(
				title=f"AI Call Center: sync {dt} {dn}",
				message=str(e),
			)
			raise
