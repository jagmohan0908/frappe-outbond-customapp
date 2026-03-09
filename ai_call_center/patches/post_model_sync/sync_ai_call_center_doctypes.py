# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import frappe

from ai_call_center.install import sync_doctypes_and_report


def execute():
	"""Sync AI Call Center DocTypes and Report from app JSON files (run on migrate)."""
	sync_doctypes_and_report()
