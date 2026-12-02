const TD_API = "trader_desk.api.";

frappe.pages["trader-desk"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Trader Desk"),
		single_column: true,
	});
	wrapper.trader_desk = new TraderDesk(wrapper);
};

frappe.pages["trader-desk"].on_page_show = function (wrapper) {
	wrapper.trader_desk && wrapper.trader_desk.refresh();
};

class TraderDesk {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.page = wrapper.page;
		this.tab = "today";
		this.ctx = null;
		this.$body = $(`<div class="trader-desk"></div>`).appendTo(this.page.main);
		this.make_filters();
		this.make_actions();
		this.make_tabs();
		this.load_context().then(() => this.refresh());
	}

	// ---------- helpers ----------
	call(method, args, freeze) {
		return frappe
			.call({ method: TD_API + method, args: { company: this.company(), ...args }, freeze: !!freeze })
			.then((r) => r.message);
	}

	company() {
		return this.filters.company.get_value() || (this.ctx && this.ctx.company);
	}

	money(value) {
		return format_currency(value || 0, this.ctx ? this.ctx.currency : undefined);
	}

	qty(value) {
		return format_number(value || 0, null, 2);
	}

	esc(value) {
		return frappe.utils.escape_html(value == null ? "" : String(value));
	}

	link(doctype, name, label) {
		if (!name) return "";
		return `<a href="/app/${frappe.router.slug(doctype)}/${encodeURIComponent(name)}">${this.esc(
			label || name
		)}</a>`;
	}

	cash_field(fieldname, label, reqd) {
		return {
			fieldname,
			label,
			fieldtype: "Select",
			reqd: reqd ? 1 : 0,
			options: [""].concat((this.ctx.cash_accounts || []).map((a) => a.name)),
			default: this.ctx.settings.default_cash_account || "",
		};
	}

	done(message) {
		frappe.show_alert({ message, indicator: "green" });
		this.refresh();
	}

	table(columns, rows, totals) {
		if (!rows || !rows.length) {
			return `<div class="td-empty">${__("Nothing to show for this period.")}</div>`;
		}
		const head = columns
			.map((c) => `<th class="${c.num ? "num" : ""}">${this.esc(c.label)}</th>`)
			.join("");
		const body = rows
			.map(
				(row) =>
					"<tr>" +
					columns
						.map(
							(c) =>
								`<td class="${c.num ? "num" : ""}">${
									c.render ? c.render(row) : this.esc(row[c.field])
								}</td>`
						)
						.join("") +
					"</tr>"
			)
			.join("");
		let foot = "";
		if (totals) {
			foot =
				"<tfoot><tr>" +
				columns
					.map(
						(c, i) =>
							`<td class="${c.num ? "num" : ""}">${
								i === 0
									? __("Total")
									: totals[c.field] != null
									? this.money(totals[c.field])
									: ""
							}</td>`
					)
					.join("") +
				"</tr></tfoot>";
		}
		return `<div class="td-table-wrap"><table class="td-table"><thead><tr>${head}</tr></thead><tbody>${body}</tbody>${foot}</table></div>`;
	}

	download_csv(filename, columns, rows) {
		const data = [columns.map((c) => c.label)].concat(
			rows.map((row) => columns.map((c) => (row[c.field] == null ? "" : row[c.field])))
		);
		frappe.tools.downloadify(data, null, filename);
	}

	// ---------- layout ----------
	make_filters() {
		this.filters = {
			company: this.page.add_field({
				fieldname: "company",
				label: __("Company"),
				fieldtype: "Link",
				options: "Company",
				change: () => this.load_context().then(() => this.refresh()),
			}),
			from_date: this.page.add_field({
				fieldname: "from_date",
				label: __("From"),
				fieldtype: "Date",
				default: frappe.datetime.month_start(),
				change: () => this.refresh(),
			}),
			to_date: this.page.add_field({
				fieldname: "to_date",
				label: __("To"),
				fieldtype: "Date",
				default: frappe.datetime.get_today(),
				change: () => this.refresh(),
			}),
		};
	}

	make_actions() {
		this.page.set_primary_action(__("Quick Sale"), () => this.quick_sale(), "add");
		this.page.set_secondary_action(__("Quick Purchase"), () => this.quick_purchase());
		this.page.add_inner_button(__("Pay Supplier"), () => this.payment("Supplier"));
		this.page.add_inner_button(__("Receive from Customer"), () => this.payment("Customer"));
	}

	make_tabs() {
		const tabs = [
			["today", __("Today")],
			["partners", __("Suppliers & Customers")],
			["stock", __("Stock & Profit")],
			["expenses", __("Expenses & Drawings")],
			["staff", __("Staff")],
			["setup", __("Setup")],
		];
		this.$tabs = $(`<ul class="nav nav-tabs td-tabs"></ul>`).appendTo(this.$body);
		tabs.forEach(([key, label]) => {
			$(`<li class="nav-item"><a class="nav-link" data-tab="${key}">${label}</a></li>`).appendTo(
				this.$tabs
			);
		});
		this.$tabs.on("click", "a", (e) => {
			this.tab = $(e.currentTarget).data("tab");
			this.refresh();
		});
		this.$content = $(`<div class="td-content"></div>`).appendTo(this.$body);
	}

	load_context() {
		return frappe
			.call({
				method: TD_API + "get_context",
				args: { company: this.filters.company.get_value() || null },
			})
			.then((r) => {
				this.ctx = r.message;
				if (!this.filters.company.get_value()) {
					this.filters.company.set_value(this.ctx.company);
				}
			});
	}

	refresh() {
		if (!this.ctx) return;
		this.$tabs.find("a").removeClass("active");
		this.$tabs.find(`a[data-tab="${this.tab}"]`).addClass("active");
		this.$content.html(`<div class="td-empty">${__("Loading...")}</div>`);
		const render = {
			today: () => this.render_today(),
			partners: () => this.render_partners(),
			stock: () => this.render_stock(),
			expenses: () => this.render_expenses(),
			staff: () => this.render_staff(),
			setup: () => this.render_setup(),
		}[this.tab];
		render();
	}

	period() {
		return { from_date: this.filters.from_date.get_value(), to_date: this.filters.to_date.get_value() };
	}

	// ---------- Today ----------
	render_today() {
		const date = this.filters.to_date.get_value();
		this.call("today", { date }).then((data) => {
			const s = data.summary;
			const kpi = (label, value) =>
				`<div class="td-kpi"><div class="label">${label}</div><div class="value">${value}</div></div>`;
			const kpis =
				`<div class="td-kpis">` +
				kpi(__("Sales"), this.money(s.sales)) +
				kpi(__("Cost of Goods Sold"), this.money(s.cogs)) +
				kpi(__("Gross Profit"), this.money(s.gross_profit)) +
				kpi(__("Margin"), `${format_number(s.margin, null, 2)}%`) +
				kpi(__("Cash & Bank"), this.money(s.cash)) +
				kpi(__("To Pay Suppliers"), this.money(s.payable)) +
				kpi(__("To Receive from Customers"), this.money(s.receivable)) +
				`</div>`;
			const register = this.table(
				[
					{ label: __("Type"), field: "type" },
					{ label: __("Reference"), render: (r) => this.link(r.doctype, r.name) },
					{ label: __("Name"), field: "party" },
					{ label: __("Amount"), num: true, render: (r) => this.money(r.grand_total) },
				],
				data.register
			);
			this.$content.html(
				`<p class="text-muted">${__("Figures for {0}. Balances are as at that day.", [
					frappe.datetime.str_to_user(date),
				])}</p>` +
					kpis +
					`<div class="td-section"><h5>${__("Trade register")}</h5>${register}</div>`
			);
		});
	}

	// ---------- Suppliers & Customers ----------
	render_partners() {
		this.party_type = this.party_type || "Supplier";
		this.call("partner_balances", { party_type: this.party_type, ...this.period() }).then((rows) => {
			const suppliers = this.party_type === "Supplier";
			const statuses = {
				payable: __("Payable"),
				receivable: __("To Receive"),
				advance: __("Advance"),
				settled: __("Settled"),
			};
			const columns = [
				{
					label: __("Name"),
					field: "party_name",
					render: (r) => this.link(this.party_type, r.party, r.party_name),
				},
				{ label: __("Opening"), field: "opening", num: true, render: (r) => this.money(r.opening) },
				{
					label: suppliers ? __("Purchases (Bills)") : __("Sales (Invoices)"),
					field: "increases",
					num: true,
					render: (r) => this.money(r.increases),
				},
				{
					label: suppliers ? __("Payments Made") : __("Payments Received"),
					field: "decreases",
					num: true,
					render: (r) => this.money(r.decreases),
				},
				{
					label: __("Closing Balance"),
					field: "closing",
					num: true,
					render: (r) => this.money(r.closing),
				},
				{ label: __("Status"), field: "status", render: (r) => statuses[r.status] },
				{
					label: "",
					render: (r) =>
						`<a class="btn btn-xs btn-default td-pay" data-party="${this.esc(r.party)}">${
							suppliers ? __("Pay") : __("Receive")
						}</a> ` +
						`<a class="btn btn-xs btn-default td-ledger" data-party="${this.esc(r.party)}">${__(
							"Ledger"
						)}</a>`,
				},
			];
			const totals = {};
			["opening", "increases", "decreases", "closing"].forEach(
				(f) => (totals[f] = rows.reduce((sum, r) => sum + (r[f] || 0), 0))
			);
			this.$content.html(
				`<div class="td-toolbar">
					<div class="btn-group">
						<button class="btn btn-sm ${suppliers ? "btn-primary" : "btn-default"}" data-mode="Supplier">${__(
					"Suppliers"
				)}</button>
						<button class="btn btn-sm ${suppliers ? "btn-default" : "btn-primary"}" data-mode="Customer">${__(
					"Customers (Debtors)"
				)}</button>
					</div>
					<button class="btn btn-sm btn-default td-csv">${__("Download CSV")}</button>
				</div>` + this.table(columns, rows, totals)
			);
			this.$content.find("[data-mode]").on("click", (e) => {
				this.party_type = $(e.currentTarget).data("mode");
				this.render_partners();
			});
			this.$content
				.find(".td-pay")
				.on("click", (e) => this.payment(this.party_type, $(e.currentTarget).data("party")));
			this.$content.find(".td-ledger").on("click", (e) => {
				frappe.route_options = {
					company: this.company(),
					party_type: this.party_type,
					party: [$(e.currentTarget).data("party")],
					from_date: this.period().from_date,
					to_date: this.period().to_date,
				};
				frappe.set_route("query-report", "General Ledger");
			});
			this.$content.find(".td-csv").on("click", () =>
				this.download_csv(
					`${this.party_type}-balances`,
					columns.filter((c) => c.field),
					rows
				)
			);
		});
	}

	// ---------- Stock & Profit ----------
	render_stock() {
		this.group_by = this.group_by || "supplier_item";
		this.call("stock_profit", { group_by: this.group_by, ...this.period() }).then((data) => {
			const show_supplier = this.group_by !== "item";
			const show_item = this.group_by !== "supplier";
			const m = (field, label) => ({ label, field, num: true, render: (r) => this.money(r[field]) });
			const q = (field, label) => ({ label, field, num: true, render: (r) => this.qty(r[field]) });
			const columns = [
				show_supplier && { label: __("Supplier"), field: "supplier_name" },
				show_item && {
					label: __("Item"),
					field: "item_name",
					render: (r) => this.link("Item", r.item_code, r.item_name),
				},
				show_item && q("opening_qty", __("Opening Qty")),
				m("opening_value", __("Opening Value")),
				show_item && q("received_qty", __("Received Qty")),
				m("received_value", __("Purchases")),
				show_item && q("sold_qty", __("Sold Qty")),
				m("sales", __("Sales")),
				m("cogs", __("Cost of Sales")),
				show_item && q("loss_qty", __("Loss Qty")),
				m("loss_value", __("Loss Value")),
				show_item && q("closing_qty", __("Closing Qty")),
				show_item && m("average_cost", __("Avg Cost")),
				m("closing_value", __("Closing at Cost")),
				show_item && m("closing_sale_value", __("Closing at Sale Price")),
				m("profit", __("Profit")),
				{
					label: __("Margin %"),
					field: "margin",
					num: true,
					render: (r) => format_number(r.margin, null, 2),
				},
			].filter(Boolean);
			const options = [
				["supplier_item", __("Supplier × Item")],
				["supplier", __("By Supplier")],
				["item", __("By Item")],
			]
				.map(
					([value, label]) =>
						`<option value="${value}" ${
							value === this.group_by ? "selected" : ""
						}>${label}</option>`
				)
				.join("");
			this.$content.html(
				`<div class="td-toolbar">
					<select class="form-control input-sm td-group" style="width:auto">${options}</select>
					<button class="btn btn-sm btn-default td-csv">${__("Download CSV")}</button>
				</div>` + this.table(columns, data.rows, data.totals)
			);
			this.$content.find(".td-group").on("change", (e) => {
				this.group_by = $(e.currentTarget).val();
				this.render_stock();
			});
			this.$content
				.find(".td-csv")
				.on("click", () => this.download_csv("stock-and-profit", columns, data.rows));
		});
	}

	// ---------- Expenses & Drawings ----------
	render_expenses() {
		this.call("cash_entries", this.period()).then((rows) => {
			const columns = [
				{ label: __("Date"), render: (r) => frappe.datetime.str_to_user(r.posting_date) },
				{ label: __("Type"), field: "entry_type" },
				{ label: __("Account"), field: "account" },
				{ label: __("Paid From"), field: "cash_account" },
				{ label: __("Note"), field: "memo" },
				{ label: __("Amount"), field: "amount", num: true, render: (r) => this.money(r.amount) },
				{ label: __("Reference"), render: (r) => this.link("Journal Entry", r.journal_entry) },
			];
			const total = rows.reduce((sum, r) => sum + r.amount, 0);
			this.$content.html(
				`<div class="td-toolbar">
					<button class="btn btn-sm btn-primary td-expense">${__("Add Expense")}</button>
					<button class="btn btn-sm btn-default td-drawing">${__("Owner Drawing")}</button>
				</div>` + this.table(columns, rows, { amount: total })
			);
			this.$content.find(".td-expense").on("click", () => this.cash_entry("Expense"));
			this.$content.find(".td-drawing").on("click", () => this.cash_entry("Owner Drawing"));
		});
	}

	cash_entry(entry_type) {
		const fields = [
			{
				fieldname: "posting_date",
				label: __("Date"),
				fieldtype: "Date",
				reqd: 1,
				default: frappe.datetime.get_today(),
			},
			entry_type === "Expense" && {
				fieldname: "account",
				label: __("Expense type"),
				fieldtype: "Select",
				reqd: 1,
				options: [""].concat(this.ctx.expense_accounts.map((a) => a.name)),
			},
			{ fieldname: "amount", label: __("Amount"), fieldtype: "Currency", reqd: 1 },
			this.cash_field("cash_account", __("Paid from"), true),
			{ fieldname: "memo", label: __("Note"), fieldtype: "Small Text" },
		].filter(Boolean);
		const dialog = new frappe.ui.Dialog({
			title: entry_type === "Expense" ? __("Add Expense") : __("Owner Drawing"),
			fields,
			primary_action_label: __("Save"),
			primary_action: (values) => {
				this.call("add_cash_entry", { entry_type, ...values }, true).then(() => {
					dialog.hide();
					this.done(__("Entry recorded."));
				});
			},
		});
		dialog.show();
	}

	// ---------- Staff ----------
	render_staff() {
		const date = this.filters.to_date.get_value();
		this.call("staff", { posting_date: date }).then((data) => {
			const rows = data.employees;
			if (!rows.length) {
				this.$content.html(`<div class="td-empty">${__("No active employees.")}</div>`);
				return;
			}
			const body = rows
				.map(
					(e) => `<tr data-employee="${this.esc(e.name)}">
					<td>${this.link("Employee", e.name, e.employee_name)}</td>
					<td class="num"><input type="number" step="any" min="0" class="form-control input-xs td-daily" value="${
						e.trader_daily_wage || ""
					}"></td>
					<td class="num"><input type="number" step="any" min="0" class="form-control input-xs td-gross" value="${
						e.paid ? "" : e.trader_daily_wage || ""
					}" ${e.paid ? "disabled" : ""}></td>
					<td class="num">${this.money(e.outstanding)}</td>
					<td class="num"><input type="number" step="any" min="0" class="form-control input-xs td-recovery" ${
						e.paid || !e.outstanding ? "disabled" : ""
					}></td>
					<td>${e.paid ? `<span class="indicator-pill green">${__("Paid today")}</span>` : ""}</td>
					<td><a class="btn btn-xs btn-default td-advance">${__("Give Advance")}</a></td>
				</tr>`
				)
				.join("");
			const history = this.table(
				[
					{ label: __("Date"), render: (r) => frappe.datetime.str_to_user(r.posting_date) },
					{ label: __("Employee"), field: "employee_name" },
					{ label: __("Wage"), num: true, render: (r) => this.money(r.gross) },
					{
						label: __("Advance Deducted"),
						num: true,
						render: (r) => this.money(r.advance_recovered),
					},
					{ label: __("Cash Paid"), num: true, render: (r) => this.money(r.net) },
					{ label: __("Reference"), render: (r) => this.link("Journal Entry", r.journal_entry) },
				],
				data.history
			);
			this.$content.html(
				`<p class="text-muted">${__("Wages for {0}.", [frappe.datetime.str_to_user(date)])}</p>
				<div class="td-toolbar">
					<button class="btn btn-sm btn-primary td-pay-wages">${__("Pay Wages")}</button>
					<button class="btn btn-sm btn-default td-save-wages">${__("Save Daily Wages")}</button>
				</div>
				<div class="td-table-wrap"><table class="td-table">
					<thead><tr><th>${__("Employee")}</th><th class="num">${__("Daily wage")}</th><th class="num">${__(
					"Wage today"
				)}</th>
					<th class="num">${__("Advance outstanding")}</th><th class="num">${__(
					"Deduct from advance"
				)}</th><th></th><th></th></tr></thead>
					<tbody>${body}</tbody></table></div>
				<div class="td-section"><h5>${__("Recent wage payments")}</h5>${history}</div>`
			);
			const read_rows = (selector) =>
				this.$content
					.find("tbody tr[data-employee]")
					.toArray()
					.map((tr) => ({
						employee: $(tr).data("employee"),
						value: parseFloat($(tr).find(selector).val()) || 0,
						$tr: $(tr),
					}));
			this.$content.find(".td-save-wages").on("click", () => {
				const wages = read_rows(".td-daily").map((r) => ({
					employee: r.employee,
					daily_wage: r.value,
				}));
				frappe
					.call({ method: TD_API + "save_daily_wages", args: { rows: wages }, freeze: true })
					.then(() => this.done(__("Daily wages saved.")));
			});
			this.$content.find(".td-pay-wages").on("click", () => {
				const wages = read_rows(".td-gross")
					.filter((r) => r.value > 0)
					.map((r) => ({
						employee: r.employee,
						gross: r.value,
						advance_recovery: parseFloat(r.$tr.find(".td-recovery").val()) || 0,
					}));
				if (!wages.length) {
					frappe.msgprint(__("Enter a wage for at least one employee."));
					return;
				}
				const dialog = new frappe.ui.Dialog({
					title: __("Pay Wages"),
					fields: [this.cash_field("cash_account", __("Paid from"), true)],
					primary_action_label: __("Pay"),
					primary_action: (values) => {
						this.call(
							"pay_wages",
							{ rows: wages, cash_account: values.cash_account, posting_date: date },
							true
						).then(() => {
							dialog.hide();
							this.done(__("Wages paid for {0} employee(s).", [wages.length]));
						});
					},
				});
				dialog.show();
			});
			this.$content.find(".td-advance").on("click", (e) => {
				const employee = $(e.currentTarget).closest("tr").data("employee");
				const dialog = new frappe.ui.Dialog({
					title: __("Give Advance"),
					fields: [
						{
							fieldname: "posting_date",
							label: __("Date"),
							fieldtype: "Date",
							reqd: 1,
							default: date,
						},
						{ fieldname: "amount", label: __("Amount"), fieldtype: "Currency", reqd: 1 },
						this.cash_field("cash_account", __("Paid from"), true),
						{ fieldname: "memo", label: __("Note"), fieldtype: "Small Text" },
					],
					primary_action_label: __("Save"),
					primary_action: (values) => {
						this.call("give_advance", { employee, ...values }, true).then(() => {
							dialog.hide();
							this.done(__("Advance recorded."));
						});
					},
				});
				dialog.show();
			});
		});
	}

	// ---------- Setup ----------
	render_setup() {
		const s = this.ctx.settings;
		this.$content.html(
			`<h5>${__("Settings for {0}", [this.esc(this.company())])}</h5>
			<p class="text-muted">${__(
				"Each company has its own Trader Desk settings. Switch company at the top to set up another one."
			)}</p>
			<div class="row"><div class="col-md-7 td-settings"></div></div>
			<div class="td-section"><h5>${__("Opening balances & stock")}</h5>
				<div class="td-toolbar">
					<button class="btn btn-sm btn-default td-opening">${__("Enter Opening Balances")}</button>
					<button class="btn btn-sm btn-default td-import">${__("Import Opening Stock")}</button>
					<button class="btn btn-sm btn-primary td-workbook">${__("Import Excel Workbook")}</button>
				</div>
			</div>
			<p class="text-muted">${
				s.perpetual_inventory
					? __("Stock movements post to the accounts (perpetual inventory is on for this company).")
					: __(
							"Perpetual inventory is off for this company, so stock movements do not post to the accounts."
					  )
			}</p>`
		);
		if (!this.ctx.can_setup) {
			this.$content
				.find(".td-settings")
				.html(
					`<p class="text-muted">${__("Only an Accounts Manager can change these settings.")}</p>`
				);
		} else {
			const form = new frappe.ui.FieldGroup({
				parent: this.$content.find(".td-settings"),
				fields: [
					{
						fieldname: "supplier_ownership",
						label: __("Track stock separately for each supplier"),
						fieldtype: "Check",
						default: s.supplier_ownership,
						description: __(
							"Goods received are kept under the supplier they came from, and each sale picks which supplier's stock to sell."
						),
					},
					{
						fieldname: "average_costing",
						label: __("Calculate average cost automatically"),
						fieldtype: "Check",
						default: s.average_costing ? 1 : 0,
						description: __(
							"Every receipt updates the weighted-average cost; every sale and loss is valued at that cost."
						),
					},
					{
						fieldname: "walk_in_customer",
						label: __("Walk-in customer"),
						fieldtype: "Link",
						options: "Customer",
						default: s.walk_in_customer,
					},
					this.cash_field("default_cash_account", __("Default cash / bank")),
					{
						fieldname: "default_warehouse",
						label: __("Default warehouse"),
						fieldtype: "Link",
						options: "Warehouse",
						default: s.default_warehouse,
						get_query: () => ({ filters: { company: this.company(), is_group: 0 } }),
					},
					{
						fieldname: "save",
						label: __("Save Settings"),
						fieldtype: "Button",
						click: () => save(),
					},
				],
			});
			form.make();
			const save = () => {
				frappe
					.call({
						method: TD_API + "save_settings",
						args: { values: { company: this.company(), ...form.get_values() } },
						freeze: true,
					})
					.then((r) => {
						this.ctx = r.message;
						this.done(__("Settings saved."));
					});
			};
		}
		this.$content.find(".td-opening").on("click", () => this.opening_balances());
		if (!this.ctx.settings.can_post_stock) {
			// Posting opening stock needs Stock Manager; don't offer what would fail.
			this.$content.find(".td-import, .td-workbook").hide();
		}
		this.$content.find(".td-import").on("click", () => this.import_stock());
		this.$content.find(".td-workbook").on("click", () => this.import_workbook());
	}

	opening_balances() {
		const dialog = new frappe.ui.Dialog({
			title: __("Enter Opening Balances"),
			size: "large",
			fields: [
				{
					fieldname: "party_type",
					label: __("Type"),
					fieldtype: "Select",
					options: "Supplier\nCustomer",
					default: "Supplier",
					reqd: 1,
				},
				{
					fieldname: "posting_date",
					label: __("Date"),
					fieldtype: "Date",
					reqd: 1,
					default: frappe.datetime.get_today(),
				},
				{
					fieldname: "rows",
					label: __("Balances"),
					fieldtype: "Table",
					in_place_edit: true,
					data: [],
					fields: [
						{
							fieldname: "party",
							label: __("Supplier / Customer"),
							fieldtype: "Dynamic Link",
							options: "party_type",
							in_list_view: 1,
							get_options: () => dialog.get_value("party_type"),
						},
						{
							fieldname: "amount",
							label: __("Opening balance"),
							fieldtype: "Currency",
							in_list_view: 1,
						},
					],
				},
				{
					fieldname: "help",
					fieldtype: "HTML",
					options: `<p class="text-muted">${__(
						"Positive: you owe the supplier / the customer owes you. Negative: an advance."
					)}</p>`,
				},
			],
			primary_action_label: __("Post"),
			primary_action: (values) => {
				this.call(
					"post_opening_balances",
					{
						party_type: values.party_type,
						posting_date: values.posting_date,
						rows: values.rows || [],
					},
					true
				).then(() => {
					dialog.hide();
					this.done(__("Opening balances posted."));
				});
			},
		});
		dialog.show();
	}

	import_workbook() {
		let content = null;
		const dialog = new frappe.ui.Dialog({
			title: __("Import Excel Workbook"),
			size: "large",
			fields: [
				{
					fieldname: "file",
					fieldtype: "HTML",
					options: `<div class="form-group"><label class="control-label">${__(
						"Workbook (.xlsx)"
					)}</label>
						<input type="file" accept=".xlsx" class="form-control td-xlsx">
						<p class="help-box small text-muted">${__(
							"Reads the Supplier-Item Stock, Supplier Ledger Summary, Profit Entries and Suppliers-New tabs. Nothing is saved until you press Import."
						)}</p></div>`,
				},
				{
					fieldname: "posting_date",
					label: __("Opening date"),
					fieldtype: "Date",
					reqd: 1,
					default: frappe.datetime.get_today(),
				},
				{
					fieldname: "unit",
					label: __("Unit for goods sold by weight"),
					fieldtype: "Select",
					options: "Kg\nGram",
					default: "Kg",
					description: __("Use the unit the sheet's quantities and rates are in."),
					change: () => content && preview(),
				},
				{
					fieldname: "update_prices",
					label: __("Also set item selling prices"),
					fieldtype: "Check",
					default: 1,
				},
				{ fieldname: "summary", fieldtype: "HTML" },
			],
			primary_action_label: __("Import"),
			primary_action: (values) => {
				if (!content) {
					frappe.msgprint(__("Choose the workbook first."));
					return;
				}
				const args = {
					content,
					posting_date: values.posting_date,
					update_prices: values.update_prices,
					unit: values.unit,
				};
				this.call("import_workbook", args, true).then((r) => {
					dialog.hide();
					const skipped = r.skipped_missing_cost.length + r.skipped_already_stocked.length;
					frappe.msgprint(
						__(
							"Created {0} suppliers and {1} items. Opening stock: {2} rows. Opening balances: {3}. Skipped stock rows: {4}.",
							[
								r.created_suppliers,
								r.created_items,
								r.opening_stock ? r.opening_stock.rows : 0,
								r.opening_balances ? __("posted") : __("none"),
								skipped,
							]
						)
					);
					this.done(__("Workbook imported."));
				});
			},
		});
		const list = (names) =>
			names.length
				? `<div class="small text-muted">${this.esc(names.slice(0, 30).join(", "))}${
						names.length > 30 ? " …" : ""
				  }</div>`
				: "";
		const preview = () => {
			dialog.get_primary_btn().prop("disabled", true);
			this.call("preview_workbook", { content, unit: dialog.get_value("unit") }, true).then((p) => {
				const items = [
					`<li>${__("Suppliers: {0} found, {1} new will be created", [
						p.suppliers,
						p.new_suppliers.length,
					])}${list(p.new_suppliers)}</li>`,
					`<li>${__("Items: {0} found, {1} new will be created", [
						p.items,
						p.new_items.length,
					])}${list(p.new_items)}</li>`,
					`<li>${__("{0} of the new items are sold by weight and will use the unit {1}", [
						p.new_items_by_weight.length,
						this.esc(p.weight_uom || "-"),
					])}</li>`,
					`<li>${__("Opening stock: {0} supplier-item rows worth {1} at cost", [
						p.opening_stock_rows,
						this.money(p.opening_stock_value),
					])}</li>`,
				];
				if (p.missing_cost.length) {
					items.push(
						`<li class="text-danger">${__(
							"{0} rows have a quantity but no cost and will be skipped. Fill in Opening Cost / Unit in the sheet and import again.",
							[p.missing_cost.length]
						)}${list(p.missing_cost)}</li>`
					);
				}
				if (p.already_stocked.length) {
					items.push(
						`<li>${__("{0} rows already have stock and will be skipped", [
							p.already_stocked.length,
						])}${list(p.already_stocked)}</li>`
					);
				}
				if ((p.balances_already_posted || []).length) {
					items.push(
						`<li>${__("{0} suppliers already have an opening balance and will be skipped", [
							p.balances_already_posted.length,
						])}${list(p.balances_already_posted)}</li>`
					);
				}
				items.push(
					`<li>${__("Supplier opening balances: {0} ({1})", [
						p.opening_balances,
						this.money(p.opening_balance_total),
					])}</li>`
				);
				items.push(
					`<li class="text-muted">${__(
						"Profit Entries: {0} rows ({1} to {2}) are not imported; enter trades from the opening date on.",
						[p.history_rows, p.history_from || "-", p.history_to || "-"]
					)}</li>`
				);
				dialog.fields_dict.summary.$wrapper.html(
					`<div class="td-section"><h5>${__("What will happen")}</h5><ul>${items.join(
						""
					)}</ul></div>`
				);
				dialog.get_primary_btn().prop("disabled", false);
			});
		};
		dialog.get_primary_btn().prop("disabled", true);
		dialog.$wrapper.find(".td-xlsx").on("change", (e) => {
			const file = e.target.files[0];
			if (!file) return;
			const reader = new FileReader();
			reader.onload = () => {
				content = reader.result;
				preview();
			};
			reader.readAsDataURL(file);
		});
		dialog.show();
	}

	import_stock() {
		const dialog = new frappe.ui.Dialog({
			title: __("Import Opening Stock"),
			fields: [
				{
					fieldname: "posting_date",
					label: __("Date"),
					fieldtype: "Date",
					reqd: 1,
					default: frappe.datetime.get_today(),
				},
				{
					fieldname: "file",
					fieldtype: "HTML",
					options: `<div class="form-group"><label class="control-label">${__(
						"Opening stock CSV"
					)}</label>
						<input type="file" accept=".csv,text/csv" class="form-control td-file">
						<p class="help-box small text-muted">${__(
							"Columns: Supplier, Item, Opening Qty, Opening Cost / Unit, Opening Selling Price / Unit. Save the Supplier-Item Stock sheet as CSV."
						)}</p></div>`,
				},
				{
					fieldname: "update_prices",
					label: __("Also update item selling prices"),
					fieldtype: "Check",
				},
			],
			primary_action_label: __("Import"),
			primary_action: (values) => {
				const file = dialog.$wrapper.find(".td-file")[0].files[0];
				if (!file) {
					frappe.msgprint(__("Choose a CSV file."));
					return;
				}
				const reader = new FileReader();
				reader.onload = () => {
					this.call(
						"import_opening_stock",
						{
							content: reader.result,
							posting_date: values.posting_date,
							update_prices: values.update_prices,
						},
						true
					).then((result) => {
						dialog.hide();
						let message = __("Imported opening stock for {0} supplier-item row(s).", [
							result.rows,
						]);
						if (result.unknown_suppliers.length || result.unknown_items.length) {
							message +=
								"<br>" +
								__("Skipped rows. Unknown suppliers: {0}. Unknown items: {1}.", [
									this.esc(result.unknown_suppliers.join(", ") || "-"),
									this.esc(result.unknown_items.join(", ") || "-"),
								]);
							frappe.msgprint(message);
						}
						this.done(__("Opening stock imported."));
					});
				};
				reader.readAsText(file);
			},
		});
		dialog.show();
	}

	// ---------- Quick purchase / sale / payments ----------
	item_rate_fetcher(dialog, kind) {
		const me = this;
		return function () {
			const row = this.doc;
			if (!row || !row.item_code) return;
			frappe
				.call({
					method: TD_API + "item_rates",
					args: { item_code: row.item_code, company: me.company() },
				})
				.then((r) => {
					const rate = kind === "sale" ? r.message.selling : r.message.cost;
					if (rate && !row.rate) {
						row.rate = rate;
						dialog.fields_dict.items.grid.refresh();
					}
				});
		};
	}

	quick_purchase() {
		const dialog = new frappe.ui.Dialog({
			title: __("Quick Purchase"),
			size: "large",
			fields: [
				{
					fieldname: "supplier",
					label: __("Supplier"),
					fieldtype: "Link",
					options: "Supplier",
					reqd: 1,
				},
				{ fieldname: "col", fieldtype: "Column Break" },
				{
					fieldname: "posting_date",
					label: __("Date"),
					fieldtype: "Date",
					reqd: 1,
					default: frappe.datetime.get_today(),
				},
				{ fieldname: "sec", fieldtype: "Section Break" },
				{
					fieldname: "items",
					label: __("Items"),
					fieldtype: "Table",
					in_place_edit: true,
					reqd: 1,
					data: [],
					fields: [
						{
							fieldname: "item_code",
							label: __("Item"),
							fieldtype: "Link",
							options: "Item",
							in_list_view: 1,
							reqd: 1,
							onchange: null,
						},
						{
							fieldname: "qty",
							label: __("Quantity"),
							fieldtype: "Float",
							in_list_view: 1,
							reqd: 1,
						},
						{
							fieldname: "rate",
							label: __("Rate (per unit)"),
							fieldtype: "Currency",
							in_list_view: 1,
						},
					],
				},
				{ fieldname: "sec2", fieldtype: "Section Break" },
				{ fieldname: "post_bill", label: __("Post the vendor bill"), fieldtype: "Check", default: 1 },
				{ fieldname: "col2", fieldtype: "Column Break" },
				Object.assign(this.cash_field("paid_from", __("Paid now from")), {
					default: "",
					depends_on: "post_bill",
					description: __("Leave empty if not paid yet (on credit)."),
				}),
			],
			primary_action_label: __("Save Purchase"),
			primary_action: (values) => {
				this.call("quick_purchase", { ...values, items: values.items || [] }, true).then((r) => {
					dialog.hide();
					this.done(__("Purchase saved and stock received: {0}", [r.name]));
				});
			},
		});
		dialog.fields_dict.items.grid.fields_map.item_code.onchange = this.item_rate_fetcher(
			dialog,
			"purchase"
		);
		dialog.show();
	}

	quick_sale() {
		const ownership = this.ctx.settings.supplier_ownership;
		const dialog = new frappe.ui.Dialog({
			title: __("Quick Sale"),
			size: "extra-large",
			fields: [
				{
					fieldname: "customer",
					label: __("Customer"),
					fieldtype: "Link",
					options: "Customer",
					default: this.ctx.settings.walk_in_customer,
				},
				{ fieldname: "col", fieldtype: "Column Break" },
				{
					fieldname: "posting_date",
					label: __("Date"),
					fieldtype: "Date",
					reqd: 1,
					default: frappe.datetime.get_today(),
				},
				{ fieldname: "sec", fieldtype: "Section Break" },
				{
					fieldname: "items",
					label: __("Items"),
					fieldtype: "Table",
					in_place_edit: true,
					reqd: 1,
					data: [],
					fields: [
						{
							fieldname: "item_code",
							label: __("Item"),
							fieldtype: "Link",
							options: "Item",
							in_list_view: 1,
							reqd: 1,
						},
						ownership && {
							fieldname: "supplier",
							label: __("From supplier stock"),
							fieldtype: "Link",
							options: "Supplier",
							in_list_view: 1,
						},
						{ fieldname: "qty", label: __("Quantity"), fieldtype: "Float", in_list_view: 1 },
						{
							fieldname: "rate",
							label: __("Rate (per unit)"),
							fieldtype: "Currency",
							in_list_view: 1,
						},
						{
							fieldname: "amount",
							label: __("Or amount"),
							fieldtype: "Currency",
							in_list_view: 1,
						},
						{
							fieldname: "discount_amount",
							label: __("Discount"),
							fieldtype: "Currency",
							in_list_view: 1,
						},
					].filter(Boolean),
				},
				{
					fieldname: "help",
					fieldtype: "HTML",
					options: `<p class="text-muted small">${__(
						"Leave quantity empty to sell by amount: quantity = amount ÷ rate."
					)}${
						ownership
							? " " +
							  __("Leave the supplier empty to sell from any supplier's stock, oldest first.")
							: ""
					}</p>`,
				},
				{ fieldname: "sec2", fieldtype: "Section Break" },
				{
					fieldname: "post_invoice",
					label: __("Post the customer invoice"),
					fieldtype: "Check",
					default: 1,
				},
				{ fieldname: "col2", fieldtype: "Column Break" },
				Object.assign(this.cash_field("paid_to", __("Received now into")), {
					depends_on: "post_invoice",
					description: __("Leave empty if not paid yet (on credit)."),
				}),
			],
			primary_action_label: __("Save Sale"),
			primary_action: (values) => {
				this.call("quick_sale", { ...values, items: values.items || [] }, true).then((r) => {
					dialog.hide();
					this.done(__("Sale saved and stock delivered: {0}", [r.name]));
				});
			},
		});
		dialog.fields_dict.items.grid.fields_map.item_code.onchange = this.item_rate_fetcher(dialog, "sale");
		dialog.show();
	}

	payment(party_type, party) {
		const pay = party_type === "Supplier";
		const dialog = new frappe.ui.Dialog({
			title: pay ? __("Pay Supplier") : __("Receive from Customer"),
			fields: [
				{
					fieldname: "party",
					label: pay ? __("Supplier") : __("Customer"),
					fieldtype: "Link",
					options: party_type,
					reqd: 1,
					default: party,
				},
				{
					fieldname: "posting_date",
					label: __("Date"),
					fieldtype: "Date",
					reqd: 1,
					default: frappe.datetime.get_today(),
				},
				{ fieldname: "amount", label: __("Amount"), fieldtype: "Currency", reqd: 1 },
				this.cash_field("cash_account", pay ? __("Paid from") : __("Received into"), true),
				{ fieldname: "memo", label: __("Note"), fieldtype: "Data" },
			],
			primary_action_label: __("Save"),
			primary_action: (values) => {
				this.call("record_payment", { party_type, ...values }, true).then(() => {
					dialog.hide();
					this.done(__("Payment recorded."));
				});
			},
		});
		dialog.show();
	}
}
