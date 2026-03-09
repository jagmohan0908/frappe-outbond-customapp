# Copyright (c) 2025, jagmohan and contributors
# License: MIT. See LICENSE

import logging

from ai_call_center.utils import process_call_queue

logger = logging.getLogger(__name__)


def process_call_queue_job():
	"""Scheduler job: run every 1 minute to process pending AI Call Queue records."""
	try:
		process_call_queue()
	except Exception as e:
		logger.exception("process_call_queue job failed: %s", e)
		raise
