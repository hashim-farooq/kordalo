frappe.listview_settings["Client Site"] = {
	add_fields: ["status"],
	get_indicator(doc) {
		const colors = {
			Queued: "orange",
			Creating: "blue",
			Active: "green",
			Failed: "red",
			Suspended: "gray",
			Deleting: "orange",
			Deleted: "darkgrey",
		};
		return [__(doc.status), colors[doc.status] || "gray", `status,=,${doc.status}`];
	},
	onload(listview) {
		listview.page.add_inner_button(__("Find existing sites"), () =>
			frappe.call({ method: "kordalo_control.api.sync_sites", freeze: true }).then((r) => {
				const added = r.message || [];
				frappe.show_alert({
					message: added.length
						? __("Added {0}", [added.join(", ")])
						: __("Every site is already listed"),
					indicator: "green",
				});
				listview.refresh();
			})
		);
		// What the Help assistant couldn't answer on any client site: the guides to write next.
		listview.page.add_inner_button(__("Help questions"), () =>
			frappe.set_route("List", "Help Gap", { status: "Open" })
		);
	},
};
