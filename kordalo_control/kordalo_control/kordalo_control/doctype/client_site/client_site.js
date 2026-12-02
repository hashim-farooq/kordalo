const STATUS_COLORS = {
	Queued: "orange",
	Creating: "blue",
	Active: "green",
	Failed: "red",
	Suspended: "gray",
};

const PRESETS = {
	Owner: __("Everything, including users and settings"),
	Accountant: __("Companies, accounts, buying, selling, stock and reports"),
	Trader: __("Trader Desk: buying, selling, payments, stock"),
	Cashier: __("Point of Sale: open the till, sell, close and count cash"),
};

function call(frm, method, args, message) {
	return frappe
		.call({
			method: `kordalo_control.api.${method}`,
			args: Object.assign({ site: frm.doc.name }, args),
			freeze: true,
			freeze_message: message,
		})
		.then((r) => {
			frm.reload_doc();
			return r.message;
		});
}

function user_options(frm) {
	return (frm.doc.users || []).map((row) => ({
		label: row.full_name ? `${row.full_name} (${row.email})` : row.email,
		value: row.email,
	}));
}

function add_user(frm) {
	const dialog = new frappe.ui.Dialog({
		title: __("Add a user to {0}", [frm.doc.company_name]),
		fields: [
			{ fieldname: "full_name", fieldtype: "Data", label: __("Full name"), reqd: 1 },
			{ fieldname: "email", fieldtype: "Data", options: "Email", label: __("Email (login)"), reqd: 1 },
			{
				fieldname: "role_preset",
				fieldtype: "Select",
				label: __("What can they do?"),
				options: Object.keys(PRESETS).join("\n"),
				default: "Trader",
				reqd: 1,
				description: PRESETS.Trader,
				onchange() {
					dialog.set_df_property(
						"role_preset",
						"description",
						PRESETS[dialog.get_value("role_preset")]
					);
				},
			},
			{
				fieldname: "password",
				fieldtype: "Password",
				label: __("Password"),
				reqd: 1,
				description: __("At least 8 characters. Give it to them; they can change it later."),
			},
		],
		primary_action_label: __("Add user"),
		primary_action(values) {
			call(frm, "add_user", values, __("Creating the login on {0}", [frm.doc.domain])).then(() => {
				dialog.hide();
				frappe.show_alert({
					message: __("{0} can now log in at {1}", [values.email, frm.doc.domain]),
					indicator: "green",
				});
			});
		},
	});
	dialog.show();
}

function reset_password(frm) {
	const dialog = new frappe.ui.Dialog({
		title: __("Set a new password"),
		fields: [
			{
				fieldname: "email",
				fieldtype: "Select",
				label: __("User"),
				options: user_options(frm),
				reqd: 1,
			},
			{ fieldname: "password", fieldtype: "Password", label: __("New password"), reqd: 1 },
		],
		primary_action_label: __("Set password"),
		primary_action(values) {
			call(frm, "reset_password", values, __("Updating the password")).then(() => {
				dialog.hide();
				frappe.show_alert({ message: __("Password changed"), indicator: "green" });
			});
		},
	});
	dialog.show();
}

function toggle_user(frm) {
	const dialog = new frappe.ui.Dialog({
		title: __("Enable or disable a user"),
		fields: [
			{
				fieldname: "email",
				fieldtype: "Select",
				label: __("User"),
				options: user_options(frm),
				reqd: 1,
			},
			{
				fieldname: "enabled",
				fieldtype: "Select",
				label: __("Can log in"),
				options: [
					{ label: __("Yes"), value: "1" },
					{ label: __("No"), value: "0" },
				],
				default: "0",
				reqd: 1,
			},
		],
		primary_action_label: __("Save"),
		primary_action(values) {
			call(frm, "set_user_enabled", values, __("Updating the user")).then(() => dialog.hide());
		},
	});
	dialog.show();
}

frappe.ui.form.on("Client Site", {
	setup(frm) {
		frappe.realtime.on("client_site_progress", (data) => {
			if (data.name === frm.doc.name && !frm.is_dirty()) {
				frm.reload_doc();
			}
		});
	},

	refresh(frm) {
		const is_new = frm.is_new();
		frm.toggle_reqd(["owner_full_name", "owner_email", "owner_password"], is_new);
		frm.toggle_display(["owner_section", "owner_password"], is_new);
		frm.toggle_display(["features_section"], is_new || frm.doc.provisioned_on);
		frm.toggle_enable(
			["country", "currency", "fy_start_month", "company_abbr", "trader_desk", "pos"],
			is_new
		);
		frm.trigger("show_domain");
		if (is_new) {
			return;
		}

		frm.page.set_indicator(__(frm.doc.status), STATUS_COLORS[frm.doc.status] || "gray");
		const status = frm.doc.status;
		if (status === "Queued" || status === "Creating") {
			frm.dashboard.set_headline_alert(
				__("{0} is being created. This takes about five minutes; this page updates by itself.", [
					frm.doc.domain,
				]),
				"blue"
			);
		}
		if (status === "Failed") {
			frm.dashboard.set_headline_alert(
				__("Creating the site failed. See the creation log below, then retry."),
				"red"
			);
			frm.add_custom_button(__("Retry"), () =>
				call(frm, "retry", {}, __("Queuing")).then(() => frm.reload_doc())
			);
		}
		if (status === "Active" || status === "Suspended") {
			frm.add_custom_button(__("Open site"), () => window.open(`https://${frm.doc.domain}`, "_blank"));
			frm.add_custom_button(__("Add user"), () => add_user(frm), __("Users"));
			frm.add_custom_button(__("Reset password"), () => reset_password(frm), __("Users"));
			frm.add_custom_button(__("Enable / disable"), () => toggle_user(frm), __("Users"));
			frm.add_custom_button(
				__("Refresh activity"),
				() => call(frm, "refresh", {}, __("Checking {0}", [frm.doc.domain])),
				__("Site")
			);
			if (status === "Active") {
				frm.add_custom_button(
					__("Suspend"),
					() =>
						frappe.confirm(
							__("Suspend {0}? Nobody can use it until you resume it. No data is deleted.", [
								frm.doc.domain,
							]),
							() => call(frm, "set_suspended", { suspended: 1 }, __("Suspending"))
						),
					__("Site")
				);
			} else {
				frm.add_custom_button(
					__("Resume"),
					() => call(frm, "set_suspended", { suspended: 0 }, __("Resuming")),
					__("Site")
				);
			}
		}
	},

	subdomain(frm) {
		const clean = (frm.doc.subdomain || "")
			.toLowerCase()
			.trim()
			.replace(/[^a-z0-9-]+/g, "-")
			.replace(/^-+|-+$/g, "");
		if (clean !== frm.doc.subdomain) {
			frm.set_value("subdomain", clean);
		}
		frm.trigger("show_domain");
	},

	company_name(frm) {
		if (frm.is_new() && !frm.doc.subdomain && frm.doc.company_name) {
			const words = frm.doc.company_name.toLowerCase().match(/[a-z0-9]+/g) || [];
			frm.set_value(
				"subdomain",
				words
					.filter((w) => !["and", "co", "the", "of", "pvt", "ltd"].includes(w))
					.join("")
					.slice(0, 40)
			);
		}
	},

	show_domain(frm) {
		if (!frm.is_new()) {
			return;
		}
		const base = frappe.boot.kordalo_client_base_domain || "kordalo.com";
		const sub = frm.doc.subdomain || __("name");
		frm.set_df_property(
			"subdomain",
			"description",
			__("The site will be at {0}", [`<b>https://${frappe.utils.escape_html(sub)}.${base}</b>`])
		);
	},
});
