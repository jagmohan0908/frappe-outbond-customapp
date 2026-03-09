// Copyright (c) 2025, jagmohan and contributors
// For license information, please see license.txt

frappe.listview_settings["AI Call Queue"] = {
	get_indicator(doc) {
		const status = doc.call_status;
		const colors = {
			Pending: "orange",
			Calling: "blue",
			Approved: "green",
			Rejected: "red",
			"No Answer": "gray",
			Failed: "red",
		};
		return [__(status), colors[status] || "blue", `status,=,${status}`];
	},
};
