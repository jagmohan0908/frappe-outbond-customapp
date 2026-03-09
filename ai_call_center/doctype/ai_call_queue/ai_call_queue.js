// Copyright (c) 2025, jagmohan and contributors
// For license information, please see license.txt

frappe.ui.form.on("AI Call Queue", {
	refresh(frm) {
		if (frm.doc.call_status === "Pending" && !frm.doc.sent_to_ai) {
			frm.add_custom_button(__("Send to AI Now"), () => {
				frappe.call({
					method: "ai_call_center.utils.send_to_elevenlabs",
					args: { doc_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.msgprint(r.message);
							frm.reload_doc();
						}
					},
				});
			});
		}
	},
});
