const SR_API = "trader_desk.register_api.";

frappe.pages["stock-register"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({ parent: wrapper, title: __("Stock Register"), single_column: true });
	wrapper.stock_register = new StockRegister(wrapper);
};

frappe.pages["stock-register"].on_page_show = function (wrapper) {
	wrapper.stock_register && wrapper.stock_register.refresh();
};

class StockRegister {
	constructor(wrapper) {
		this.page = wrapper.page;
		this.tab = "register";
		this.ctx = null;
		this.ticket = 0;
		this.saving = Promise.resolve();
		this.$body = $(`<div class="stock-register"></div>`).appendTo(this.page.main);
		this.make_filters();
		this.make_tabs();
		this.load_context().then(() => this.refresh());
	}

	// ---------- helpers ----------
	call(method, args, freeze) {
		return frappe
			.call({ method: SR_API + method, args: { company: this.company(), ...args }, freeze: !!freeze })
			.then((r) => r.message);
	}

	company() {
		return this.filters.company.get_value() || (this.ctx && this.ctx.company);
	}

	date() {
		return this.filters.date.get_value() || frappe.datetime.get_today();
	}

	from_date() {
		return this.filters.from_date.get_value() || this.date();
	}

	esc(value) {
		return frappe.utils.escape_html(value == null ? "" : String(value));
	}

	num(value) {
		// Up to 3 decimals, without trailing zeros: 12, 0.5, 1.234
		return value == null || value === "" ? "" : String(parseFloat(Number(value).toFixed(3)));
	}

	/** A quantity as it is stored, for editing: saving a dialog again must not round what it shows. */
	exact(value) {
		return value == null || value === "" ? "" : String(parseFloat(Number(value).toFixed(6)));
	}

	user_date(date) {
		return frappe.datetime.str_to_user(date);
	}

	item_name(row) {
		const urdu = row.urdu_name ? `<div class="sr-urdu" dir="rtl">${this.esc(row.urdu_name)}</div>` : "";
		return `<div>${this.esc(row.item_name)}</div>${urdu}`;
	}

	closing_class(value) {
		return value < 0 ? "sr-negative" : value === 0 ? "sr-empty" : "";
	}

	/** A typed quantity. Sums work as in a sheet: "1+1+1" or "=21+28". Returns null when it is not a number. */
	static parse(text) {
		const cleaned = String(text || "")
			.replace(/^=/, "")
			.replace(/[\s,]/g, "");
		if (!cleaned) return 0;
		if (!/^[+-]?(\d+\.?\d*|\.\d+)([+-](\d+\.?\d*|\.\d+))*$/.test(cleaned)) return null;
		const sum = cleaned.match(/[+-]?[\d.]+/g).reduce((total, part) => total + parseFloat(part), 0);
		return parseFloat(sum.toFixed(6));
	}

	read_input($input, allow_negative) {
		const value = StockRegister.parse($input.val());
		const wrong = value === null || (value < 0 && !allow_negative);
		$input.toggleClass("sr-invalid", wrong);
		if (wrong) {
			frappe.show_alert({ message: __("Enter a number, for example 2 or 1+1."), indicator: "red" });
			return null;
		}
		return value;
	}

	/** Saves run one after another, so quick typing never saves out of order. */
	queue(action) {
		const run = this.saving.then(action, action);
		this.saving = run.catch(() => {});
		return run;
	}

	/** Call `save` when a cell is left: if its text changed, or if its last save failed. */
	on_leave($table, save) {
		$table.on("focusout", "input", (e) => {
			const $input = $(e.target);
			if ($input.val() !== e.target.defaultValue || $input.hasClass("sr-failed")) save($input);
			else $input.removeClass("sr-invalid");
		});
	}

	/** Save one cell. It stays marked until it is saved, whatever happens to the cells next to it. */
	save_cell($input, text, action, done) {
		$input.val(text);
		$input[0].defaultValue = text;
		$input.addClass("sr-saving").removeClass("sr-failed");
		this.queue(action).then(
			(data) => {
				$input.removeClass("sr-saving sr-failed");
				done(data);
			},
			() => $input.removeClass("sr-saving").addClass("sr-failed")
		);
	}

	/** Draw only if the person is still on the same tab, company and dates when the data arrives. */
	show(promise, draw) {
		const ticket = ++this.ticket;
		return promise.then(
			(data) => {
				if (ticket === this.ticket) draw(data);
			},
			() => {
				if (ticket !== this.ticket) return;
				this.$content.html(
					this.empty(__("This could not be loaded.")) +
						this.toolbar(
							`<button class="btn btn-sm btn-default sr-retry">${__("Try Again")}</button>`
						)
				);
				this.$content.find(".sr-retry").on("click", () => this.refresh());
			}
		);
	}

	toolbar(html) {
		return `<div class="sr-toolbar">${html}</div>`;
	}

	table(head, body, foot) {
		return `<div class="sr-table-wrap"><table class="sr-table"><thead>${head}</thead><tbody>${body}</tbody>${
			foot ? `<tfoot>${foot}</tfoot>` : ""
		}</table></div>`;
	}

	empty(message) {
		return `<div class="sr-none">${message}</div>`;
	}

	print(title, html) {
		const sheet = window.open("", "_blank");
		if (!sheet) {
			frappe.msgprint(__("Allow pop-ups for this site to print."));
			return;
		}
		sheet.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${this.esc(
			title
		)}</title>
			<style>
				body { font-family: Arial, "Noto Naskh Arabic", sans-serif; font-size: 13px; margin: 24px; }
				h2 { margin: 0 0 4px; } p { margin: 0 0 12px; }
				table { width: 100%; border-collapse: collapse; }
				th, td { border: 1px solid #555; padding: 5px 8px; text-align: left; height: 18px; }
				.num { text-align: right; } .rtl { direction: rtl; text-align: right; }
				tr { break-inside: avoid; }
			</style></head><body><h2>${this.esc(title)}</h2>${html}</body></html>`);
		sheet.document.close();
		sheet.focus();
		sheet.print();
	}

	/** Text is quoted, and cannot start a formula when the file is opened in Excel. */
	static csv(rows) {
		const text = (value) =>
			`"${String(value == null ? "" : value)
				.replace(/^(?=[=+\-@\t\r])/, "'")
				.replace(/"/g, '""')}"`;
		return rows
			.map((row) => row.map((value) => (typeof value === "number" ? value : text(value))).join(","))
			.join("\r\n");
	}

	download(filename, rows) {
		// The mark in front tells Excel the file is UTF-8, so Urdu names are readable.
		const file = new Blob(["\ufeff" + StockRegister.csv(rows)], { type: "text/csv;charset=UTF-8" });
		const link = document.createElement("a");
		link.href = URL.createObjectURL(file);
		link.download = `${filename}.csv`;
		document.body.appendChild(link);
		link.click();
		link.remove();
		setTimeout(() => URL.revokeObjectURL(link.href), 1000);
	}

	// ---------- layout ----------
	make_filters() {
		const reload = () => this.ctx && this.refresh();
		this.filters = {
			company: this.page.add_field({
				fieldname: "company",
				label: __("Company"),
				fieldtype: "Link",
				options: "Company",
				change: () => this.ctx && this.load_context().then(() => this.refresh()),
			}),
			from_date: this.page.add_field({
				fieldname: "from_date",
				label: __("From"),
				fieldtype: "Date",
				default: frappe.datetime.month_start(),
				change: reload,
			}),
			date: this.page.add_field({
				fieldname: "date",
				label: __("Date"),
				fieldtype: "Date",
				default: frappe.datetime.get_today(),
				change: reload,
			}),
		};
	}

	make_tabs() {
		const tabs = [
			["register", __("Stock Count")],
			["month", __("Month Sheet")],
			["demand", __("Demand Sheet")],
			["purchase", __("Daily Purchase")],
			["slip", __("Warehouse Slip")],
			["production", __("Production")],
			["packing", __("Packing Dept.")],
			["items", __("Items & Suppliers")],
		];
		this.$tabs = $(`<ul class="nav nav-tabs sr-tabs"></ul>`).appendTo(this.$body);
		tabs.forEach(([key, label]) =>
			$(`<li class="nav-item"><a class="nav-link" data-tab="${key}">${label}</a></li>`).appendTo(
				this.$tabs
			)
		);
		this.$tabs.on("click", "a", (e) => {
			this.tab = $(e.currentTarget).data("tab");
			this.refresh();
		});
		this.$content = $(`<div class="sr-content"></div>`).appendTo(this.$body);
	}

	load_context() {
		return this.call("context").then((ctx) => {
			this.ctx = ctx;
			if (!this.filters.company.get_value()) this.filters.company.set_value(ctx.company);
		});
	}

	refresh() {
		if (!this.ctx) return;
		this.$tabs.find("a").removeClass("active");
		this.$tabs.find(`a[data-tab="${this.tab}"]`).addClass("active");
		const period = ["month", "purchase", "production", "packing"].includes(this.tab);
		this.filters.from_date.$wrapper.toggle(period);
		// Whatever is still loading belongs to the previous view.
		const ticket = ++this.ticket;
		this.$content.html(this.empty(__("Loading...")));
		if (!this.ctx.items && ["register", "month", "demand", "slip"].includes(this.tab)) {
			this.render_start();
			return;
		}
		if (period && this.from_date() > this.date()) {
			this.$content.html(
				this.empty(__("The From date is after the Date. Choose an earlier From date."))
			);
			return;
		}
		// Let a cell that is still saving finish first, so the figures shown include it.
		this.saving.then(() => ticket === this.ticket && this[`render_${this.tab}`]());
	}

	import_button() {
		return this.ctx.can_import
			? `<button class="btn btn-sm btn-default sr-import">${__("Import Stock Count Workbook")}</button>`
			: "";
	}

	bind_items_buttons() {
		this.$content.find(".sr-import").on("click", () => this.import_workbook());
		this.$content.find(".sr-add-item").on("click", () => this.edit_item());
	}

	render_start() {
		this.$content.html(
			this.empty(__("No items yet. Import your Stock Count workbook, or add items one by one.")) +
				this.toolbar(
					`${this.import_button()}<button class="btn btn-sm btn-default sr-add-item">${__(
						"Add Item"
					)}</button>`
				)
		);
		this.bind_items_buttons();
	}

	// ---------- Stock Count ----------
	register_cells(r) {
		const input = (field) =>
			`<input type="text" inputmode="decimal" autocomplete="off" class="form-control input-xs" data-field="${field}" value="${
				r[field] ? this.num(r[field]) : ""
			}" ${r.counted ? "" : "disabled"}>`;
		const recount = r.correction
			? `<div class="sr-note">${__("Recount {0}", [
					(r.correction > 0 ? "+" : "") + this.num(r.correction),
			  ])}</div>`
			: "";
		return `<td class="num">${this.esc(r.sort_order || "")}</td>
			<td>${this.item_name(r)}</td>
			<td class="num">${r.counted ? this.num(r.opening) : ""}</td>
			<td class="num">${input("issued")}</td>
			<td class="num">${input("received")}</td>
			<td class="num ${this.closing_class(r.closing)}"><b>${r.counted ? this.num(r.closing) : ""}</b>${recount}</td>
			<td class="num">${r.counted ? this.num(r.total_weight) : ""}</td>
			<td><a class="btn btn-xs btn-default sr-recount ${r.counted ? "" : "hidden"}">${__("Recount")}</a></td>`;
	}

	render_register() {
		const date = this.date();
		this.show(this.call("register", { date }), (rows) => {
			const head = `<tr><th class="num">${__("No.")}</th><th>${__("Item")}</th>
				<th class="num">${__("Opening")}</th><th class="num">${__("Issued")}</th>
				<th class="num">${__("Received")}</th><th class="num">${__("Closing")}</th>
				<th class="num">${__("Weight (kg)")}</th><th></th></tr>`;
			const body = rows
				.map((r) => `<tr data-item="${this.esc(r.name)}">${this.register_cells(r)}</tr>`)
				.join("");
			this.$content.html(
				this.toolbar(
					`<button class="btn btn-sm btn-default sr-day" data-step="-1">‹ ${__(
						"Previous day"
					)}</button>
					<button class="btn btn-sm btn-default sr-day" data-step="1">${__("Next day")} ›</button>
					<input type="text" class="form-control input-sm sr-search" placeholder="${__("Find an item")}">
					<span class="text-muted">${__("Each cell saves when you leave it.")}</span>`
				) + this.table(head, body)
			);
			this.$content.find(".sr-day").on("click", (e) => {
				this.filters.date.set_value(
					frappe.datetime.add_days(date, parseInt($(e.currentTarget).data("step")))
				);
			});
			this.$content.find(".sr-search").on("input", (e) => {
				const text = e.target.value.trim().toLowerCase();
				this.$content.find("tbody tr").each((_i, tr) => {
					$(tr).toggle(!text || $(tr).children().eq(1).text().toLowerCase().includes(text));
				});
			});
			const $table = this.$content.find("tbody");
			$table.on("keydown", "input", (e) => {
				if (!["Enter", "ArrowDown", "ArrowUp"].includes(e.key)) return;
				e.preventDefault();
				const same = $table.find(`tr:visible input[data-field="${$(e.target).data("field")}"]`);
				const next = same.get(Math.max(0, same.index(e.target) + (e.key === "ArrowUp" ? -1 : 1)));
				// On the first or last row there is no other cell to go to, so leave this one to save it.
				if (!next || next === e.target) e.target.blur();
				(next || e.target).focus();
			});
			this.on_leave($table, ($input) => {
				const value = this.read_input($input);
				if (value === null) return;
				const $tr = $input.closest("tr");
				const values = { [$input.data("field")]: value };
				this.save_cell(
					$input,
					value ? this.num(value) : "",
					() => this.call("save_row", { stock_item: $tr.data("item"), date, values }),
					(row) => this.redraw_row($tr, row)
				);
			});
			$table.on("click", ".sr-recount", (e) => this.recount($(e.target).closest("tr"), date));
		});
	}

	/** Redraw the figures but leave the inputs alone: the person may already be typing in one. */
	redraw_row($tr, row) {
		const $fresh = $(`<tr>${this.register_cells(row)}</tr>`).children();
		[2, 5, 6].forEach((i) => $tr.children().eq(i).replaceWith($fresh.eq(i)));
	}

	recount($tr, date) {
		const dialog = new frappe.ui.Dialog({
			title: __("Recount: {0}", [this.esc($tr.children().eq(1).children().first().text())]),
			fields: [
				{
					fieldname: "counted",
					label: __("Counted in the store at the end of the day"),
					fieldtype: "Data",
					reqd: 1,
					description: __("The register is corrected to this figure from this day on."),
				},
			],
			primary_action_label: __("Save"),
			primary_action: () => {
				const counted = this.read_input(dialog.fields_dict.counted.$input);
				if (counted === null) return;
				const values = { counted };
				this.queue(() =>
					this.call("save_row", { stock_item: $tr.data("item"), date, values }, true)
				).then(
					(row) => {
						dialog.hide();
						this.redraw_row($tr, row);
					},
					() => {} // the reason is shown; the dialog stays open with what was typed
				);
			},
		});
		dialog.show();
	}

	// ---------- Month Sheet ----------
	render_month() {
		const [from_date, to_date] = [this.from_date(), this.date()];
		this.show(this.call("register_range", { from_date, to_date }), (data) => {
			const short = (d) => moment(d).format("D MMM");
			// Days before an item was first counted are empty, not zero.
			const counted = (r) => r.days[r.days.length - 1].counted;
			const head =
				`<tr><th rowspan="2" class="sr-sticky">${__("Item")}</th>` +
				data.dates.map((d) => `<th colspan="3" class="sr-day-head">${short(d)}</th>`).join("") +
				`<th rowspan="2" class="num">${__("Closing")}</th><th rowspan="2" class="num">${__(
					"Weight (kg)"
				)}</th></tr><tr>` +
				data.dates
					.map(
						() =>
							`<th class="num sr-day-start">${__("Opening")}</th><th class="num">${__(
								"Issued"
							)}</th><th class="num">${__("Received")}</th>`
					)
					.join("") +
				"</tr>";
			const body = data.rows
				.map(
					(r) =>
						`<tr><td class="sr-sticky">${this.item_name(r)}</td>` +
						r.days
							.map(
								(d) =>
									`<td class="num sr-day-start ${this.closing_class(d.opening)}">${
										d.counted ? this.num(d.opening) : ""
									}</td><td class="num">${
										d.issued ? this.num(d.issued) : ""
									}</td><td class="num">${d.received ? this.num(d.received) : ""}${
										d.correction
											? `<div class="sr-note">${__("Recount {0}", [
													this.num(d.correction),
											  ])}</div>`
											: ""
									}</td>`
							)
							.join("") +
						`<td class="num ${this.closing_class(r.closing)}"><b>${
							counted(r) ? this.num(r.closing) : ""
						}</b></td><td class="num">${counted(r) ? this.num(r.total_weight) : ""}</td></tr>`
				)
				.join("");
			this.$content.html(
				this.toolbar(`<button class="btn btn-sm btn-default sr-csv">${__("Download CSV")}</button>`) +
					this.table(head, body)
			);
			this.$content.find(".sr-csv").on("click", () => {
				const rows = [
					[__("Item"), __("Urdu Name")].concat(
						...data.dates.map((d) => [
							`${d} ${__("Opening")}`,
							`${d} ${__("Issued")}`,
							`${d} ${__("Received")}`,
							`${d} ${__("Recount")}`,
						]),
						[__("Closing"), __("Weight (kg)")]
					),
				];
				data.rows.forEach((r) =>
					rows.push(
						[r.item_name, r.urdu_name || ""].concat(
							...r.days.map((d) => [
								d.counted ? d.opening : "",
								d.issued || "",
								d.received || "",
								d.correction || "",
							]),
							counted(r) ? [r.closing, r.total_weight] : ["", ""]
						)
					)
				);
				this.download(`stock-count-${from_date}-${to_date}`, rows);
			});
		});
	}

	// ---------- Demand Sheet ----------
	render_demand() {
		const date = this.date();
		this.show(this.call("demand", { date }), (rows) => {
			if (!rows.length) {
				this.$content.html(this.empty(__("Nothing has run out.")));
				return;
			}
			const head = `<tr><th class="num">${__("No.")}</th><th>${__("Item")}</th><th>${__(
				"Supplier"
			)}</th><th class="num">${__("Stock")}</th></tr>`;
			const body = rows
				.map(
					(r, i) =>
						`<tr><td class="num">${i + 1}</td><td>${this.item_name(r)}</td><td>${this.esc(
							r.supplier_name
						)}</td><td class="num ${this.closing_class(r.closing)}">${this.num(r.closing)}${
							r.closing < 0 ? ` <span class="sr-note">${__("recount")}</span>` : ""
						}</td></tr>`
				)
				.join("");
			this.$content.html(
				this.toolbar(
					`<button class="btn btn-sm btn-primary sr-print">${__("Print")}</button>
					<span class="text-muted">${__("Out of stock at the end of {0}: {1} items.", [
						this.user_date(date),
						rows.length,
					])}</span>`
				) + this.table(head, body)
			);
			this.$content.find(".sr-print").on("click", () => {
				const lines = rows
					.map(
						(r, i) =>
							`<tr><td class="num">${i + 1}</td><td>${this.esc(r.item_name)}${
								r.urdu_name ? ` / <span dir="rtl">${this.esc(r.urdu_name)}</span>` : ""
							}</td><td>${this.esc(r.supplier_name)}</td><td></td><td></td><td></td></tr>`
					)
					.join("");
				this.print(
					__("Demand Sheet"),
					`<p>${__("Stock as of")}: ${this.user_date(date)}</p><table><thead><tr><th>${__(
						"No."
					)}</th><th>${__("Items")}</th><th>${__("Supplier name")}</th><th>${__(
						"Goods Received"
					)}</th><th>${__("per (kg / carton / box)")}</th><th>${__(
						"Cost"
					)}</th></tr></thead><tbody>${lines}</tbody></table>`
				);
			});
		});
	}

	// ---------- Daily Purchase ----------
	render_purchase() {
		this.show(this.call("purchases", { from_date: this.from_date(), to_date: this.date() }), (rows) => {
			if (!rows.length) {
				this.$content.html(this.empty(__("Nothing was received in this period.")));
				return;
			}
			const head = `<tr><th>${__("Date")}</th><th>${__("Item")}</th><th>${__("Supplier")}</th>
					<th class="num">${__("Quantity")}</th><th class="num">${__("Per")}</th>
					<th class="num">${__("Gross Quantity")}</th><th class="num">${__("Cost in Rs.")}</th></tr>`;
			const gross = (r) =>
				this.num(r.gross) + (r.gross != null && r.weight_unit === "Pieces" ? ` ${__("pieces")}` : "");
			const input = (field, value, type) =>
				`<input type="text" ${
					type === "text" ? "" : 'inputmode="decimal"'
				} autocomplete="off" class="form-control input-xs ${
					type === "text" ? "sr-text" : ""
				}" data-field="${field}" value="${this.esc(value)}">`;
			const body = rows
				.map(
					(r, i) => `<tr data-index="${i}">
						<td>${this.user_date(r.posting_date)}</td><td>${this.item_name(r)}</td>
						<td>${input("supplier", r.supplier || "", "text")}</td>
						<td class="num">${this.num(r.received)}</td>
						<td class="num">${input("per_unit", r.per_unit ? this.num(r.per_unit) : "")}</td>
						<td class="num sr-gross">${gross(r)}</td>
						<td class="num">${input("cost", r.cost ? this.num(r.cost) : "")}</td></tr>`
				)
				.join("");
			const total = () => this.num(rows.reduce((sum, r) => sum + (r.cost || 0), 0));
			this.$content.html(
				this.table(
					head,
					body,
					`<tr><td colspan="6">${__("Total")}</td><td class="num sr-total">${total()}</td></tr>`
				)
			);
			this.on_leave(this.$content.find("tbody"), ($input) => {
				const $tr = $input.closest("tr");
				const row = rows[$tr.data("index")];
				const field = $input.data("field");
				const value = field === "supplier" ? $input.val().trim() : this.read_input($input);
				if (value === null) return;
				const text = field === "supplier" ? value : value ? this.num(value) : "";
				this.save_cell(
					$input,
					text,
					() =>
						this.call("save_purchase", {
							stock_item: row.stock_item,
							date: row.posting_date,
							values: { [field]: value },
						}),
					(saved) => {
						Object.assign(row, saved);
						$tr.find(".sr-gross").text(gross(row));
						$tr.closest("table").find(".sr-total").text(total());
					}
				);
			});
		});
	}

	// ---------- Warehouse Slip ----------
	render_slip() {
		const date = this.date();
		this.show(this.call("register", { date }), (rows) => {
			const label = (r) => this.esc(r.urdu_name || r.item_name);
			const goods_in = rows.filter((r) => r.received);
			const goods_out = rows.filter((r) => r.issued);
			const table = (inside, outside, lines) => {
				let body = "";
				for (let i = 0; i < Math.max(lines, inside.length, outside.length); i++) {
					const [a, b] = [inside[i], outside[i]];
					body += `<tr><td class="num">${i + 1}</td><td class="rtl" dir="rtl">${
						a ? label(a) : ""
					}</td><td class="num">${a ? this.num(a.received) : ""}</td><td class="num">${
						i + 1
					}</td><td class="rtl" dir="rtl">${b ? label(b) : ""}</td><td class="num">${
						b ? this.num(b.issued) : ""
					}</td></tr>`;
				}
				return `<table class="sr-table"><thead><tr><th>${__(
					"No."
				)}</th><th class="rtl">سامان اندر گیا</th><th>${__("Qty")}</th><th>${__(
					"No."
				)}</th><th class="rtl">سامان باہر چلا گیا</th><th>${__(
					"Qty"
				)}</th></tr></thead><tbody>${body}</tbody></table>`;
			};
			this.$content.html(
				this.toolbar(
					`<button class="btn btn-sm btn-primary sr-print">${__("Print")}</button>
					<button class="btn btn-sm btn-default sr-print-blank">${__("Print Blank Slip")}</button>`
				) +
					(goods_in.length || goods_out.length
						? `<div class="sr-table-wrap">${table(goods_in, goods_out, 0)}</div>`
						: this.empty(__("Nothing went in or out on {0}.", [this.user_date(date)])))
			);
			const heading = `<p>${__("Date")}: ${this.user_date(date)}</p>`;
			this.$content
				.find(".sr-print")
				.on("click", () => this.print(__("Warehouse"), heading + table(goods_in, goods_out, 26)));
			this.$content
				.find(".sr-print-blank")
				.on("click", () =>
					this.print(__("Warehouse"), `<p>${__("Date")}: ____________</p>` + table([], [], 26))
				);
		});
	}

	// ---------- Production ----------
	render_production() {
		this.show(
			this.call("production_sheet", { from_date: this.from_date(), to_date: this.date() }),
			(processes) => {
				if (!processes.length) {
					this.$content.html(
						this.empty(__("Roasting, frying, shelling and packing are recorded here.")) +
							this.toolbar(
								`<button class="btn btn-sm btn-primary sr-standard">${__(
									"Set Up Production Sheets"
								)}</button>`
							)
					);
					this.$content
						.find(".sr-standard")
						.on("click", () =>
							this.call("add_standard_processes", {}, true).then(() => this.refresh())
						);
					return;
				}
				const sections = processes
					.filter((p) => p.entries.length)
					.map((p) => this.production_table(p))
					.join("");
				this.$content.html(
					this.toolbar(
						`<button class="btn btn-sm btn-primary sr-add-entry">${__("Add Entry")}</button>`
					) + (sections || this.empty(__("Nothing was recorded in this period.")))
				);
				this.$content
					.find(".sr-add-entry")
					.on("click", () => this.edit_production(processes, null, null));
				this.$content.find("[data-entry]").on("click", (e) => {
					const name = $(e.currentTarget).data("entry");
					const process = processes.find((p) => p.entries.some((x) => x.name === name));
					this.edit_production(
						processes,
						process,
						process.entries.find((x) => x.name === name)
					);
				});
			}
		);
	}

	production_table(p) {
		const packing = p.kind === "Packing";
		const head = `<tr><th>${__("Date")}</th><th class="num">${this.esc(p.input_label)}</th>
			<th class="num">${this.esc(p.output_label)}</th>${
			p.extra_label ? `<th class="num">${this.esc(p.extra_label)}</th>` : ""
		}<th class="num">${this.esc(
			p.loss_label || __("Difference")
		)}</th><th class="num">%</th><th></th></tr>`;
		const cell = (value) => `<td class="num">${this.num(value)}</td>`;
		const body = p.entries
			.map(
				(e) =>
					`<tr><td>${this.user_date(e.posting_date)}</td>${cell(e.input_qty)}${
						e.pending
							? `<td class="num sr-note">${__("not weighed yet")}</td>`
							: cell(e.output_qty)
					}${p.extra_label ? cell(e.extra_qty) : ""}${
						e.pending
							? "<td></td><td></td>"
							: cell(e.loss) + cell(e.input_weight ? (e.loss / e.input_weight) * 100 : 0)
					}<td><a class="btn btn-xs btn-default" data-entry="${this.esc(e.name)}">${__(
						"Edit"
					)}</a></td></tr>`
			)
			.join("");
		const t = p.totals;
		const foot = `<tr><td>${__("Total")}</td><td class="num">${this.num(t.input_weight)}${
			packing ? " kg" : ""
		}</td>${cell(t.output_qty)}${p.extra_label ? cell(t.extra_qty) : ""}${cell(t.loss)}${cell(
			t.loss_percent
		)}<td></td></tr>`;
		const pending = t.pending_weight
			? `<p class="sr-note">${__("{0} kg has no finished weight yet and is not in the total.", [
					this.num(t.pending_weight),
			  ])}</p>`
			: "";
		return `<div class="sr-section"><h5>${this.esc(p.process_name)}</h5>${this.table(
			head,
			body,
			foot
		)}${pending}</div>`;
	}

	edit_production(processes, process, entry) {
		const chosen = (name) => process || processes.find((p) => p.name === name);
		const relabel = () => {
			const p = chosen(dialog.get_value("process"));
			if (!p) return;
			dialog.set_df_property("input_qty", "label", this.esc(p.input_label) || __("Goes in"));
			dialog.set_df_property("output_qty", "label", this.esc(p.output_label) || __("Comes out"));
			dialog.set_df_property(
				"output_qty",
				"description",
				p.kind === "Packing"
					? __("Leave empty for {0} packs per carton.", [this.num(p.unit_weight)])
					: __("Leave empty until it is weighed.")
			);
			dialog.set_df_property("extra_qty", "label", this.esc(p.extra_label));
			dialog.set_df_property("extra_qty", "hidden", p.extra_label ? 0 : 1);
		};
		const save = (form) => {
			const p = chosen(form.process);
			const values = {
				name: entry ? entry.name : undefined,
				production_process: p.name,
				posting_date: form.posting_date,
			};
			// The second product is only sent for a process that has one: a number typed before switching
			// to another process is hidden, not wanted.
			for (const field of ["input_qty", "output_qty"].concat(p.extra_label ? "extra_qty" : [])) {
				values[field] = this.read_input(dialog.fields_dict[field].$input);
				if (values[field] === null) return;
			}
			this.call("save_production", { values }, true).then(() => {
				dialog.hide();
				frappe.show_alert({ message: __("Entry saved."), indicator: "green" });
				this.refresh();
			});
		};
		const dialog = new frappe.ui.Dialog({
			title: process ? this.esc(process.process_name) : __("Add Entry"),
			fields: [
				!process && {
					fieldname: "process",
					label: __("Process"),
					fieldtype: "Select",
					options: [{ value: "", label: "" }].concat(
						processes.map((p) => ({ value: p.name, label: this.esc(p.process_name) }))
					),
					reqd: 1,
					change: () => relabel(),
				},
				{
					fieldname: "posting_date",
					label: __("Date"),
					fieldtype: "Date",
					reqd: 1,
					default: entry ? entry.posting_date : this.date(),
				},
				{
					fieldname: "input_qty",
					label: __("Goes in"),
					fieldtype: "Data",
					reqd: 1,
					default: entry ? this.exact(entry.input_qty) : "",
				},
				{
					fieldname: "output_qty",
					label: __("Comes out"),
					fieldtype: "Data",
					default: entry && entry.output_qty ? this.exact(entry.output_qty) : "",
				},
				{
					fieldname: "extra_qty",
					label: __("Also comes out"),
					fieldtype: "Data",
					hidden: 1,
					default: entry && entry.extra_qty ? this.exact(entry.extra_qty) : "",
				},
			].filter(Boolean),
			primary_action_label: __("Save"),
			primary_action: save,
		});
		if (entry) {
			dialog.set_secondary_action_label(__("Delete"));
			dialog.set_secondary_action(() =>
				frappe.confirm(__("Delete this entry?"), () =>
					this.call("delete_production", { name: entry.name }, true).then(() => {
						dialog.hide();
						this.refresh();
					})
				)
			);
		}
		relabel();
		dialog.show();
	}

	// ---------- Packing Dept. ----------
	render_packing() {
		this.show(
			this.call("packing_sheet", { from_date: this.from_date(), to_date: this.date() }),
			(data) => {
				if (!data.rows.length) {
					this.$content.html(this.empty(__("Nothing was packed in this period.")));
					return;
				}
				const head =
					`<tr><th>${__("Date")}</th>` +
					data.columns.map((c) => `<th class="num">${this.esc(c.label)}</th>`).join("") +
					"</tr>";
				const body = data.rows
					.map(
						(r) =>
							`<tr><td>${this.user_date(r.date)}</td>` +
							data.columns
								.map(
									(c) =>
										`<td class="num">${
											r.packs[c.name] ? this.num(r.packs[c.name]) : ""
										}</td>`
								)
								.join("") +
							"</tr>"
					)
					.join("");
				const foot =
					`<tr><td>${__("Total")}</td>` +
					data.columns
						.map((c) => {
							const total = data.rows.reduce((sum, r) => sum + (r.packs[c.name] || 0), 0);
							return `<td class="num">${total ? this.num(total) : ""}</td>`;
						})
						.join("") +
					"</tr>";
				this.$content.html(
					this.toolbar(`<span class="text-muted">${__("1 kg packs made each day.")}</span>`) +
						this.table(head, body, foot)
				);
			}
		);
	}

	// ---------- Items & Suppliers ----------
	render_items() {
		this.show(this.call("items"), (rows) => {
			const head = `<tr><th class="num">${__("No.")}</th><th>${__("Item")}</th><th class="num">${__(
				"Weight per Pack"
			)}</th><th>${__("Supplier")}</th><th>${__("Supplier 2")}</th><th>${__(
				"Supplier 3"
			)}</th><th></th></tr>`;
			const body = rows
				.map(
					(r, i) =>
						`<tr class="${r.disabled ? "text-muted" : ""}"><td class="num">${
							r.sort_order || ""
						}</td><td>${this.item_name(r)}</td><td class="num">${
							r.pack_weight
								? `${this.num(r.pack_weight)} ${
										r.weight_unit === "Pieces" ? __("pieces") : __("kg")
								  }`
								: ""
						}</td><td>${this.esc(r.supplier_name)}</td><td>${this.esc(
							r.supplier_2
						)}</td><td>${this.esc(r.supplier_3)}</td><td>${
							r.disabled ? `<span class="sr-note">${__("Disabled")}</span> ` : ""
						}<a class="btn btn-xs btn-default" data-index="${i}">${__("Edit")}</a></td></tr>`
				)
				.join("");
			this.$content.html(
				this.toolbar(
					`<button class="btn btn-sm btn-primary sr-add-item">${__(
						"Add Item"
					)}</button>${this.import_button()}`
				) + (rows.length ? this.table(head, body) : this.empty(__("No items yet.")))
			);
			this.bind_items_buttons();
			this.$content
				.find("[data-index]")
				.on("click", (e) => this.edit_item(rows[$(e.currentTarget).data("index")]));
		});
	}

	edit_item(item) {
		const row = item || { weight_unit: "Kg", opening_date: this.date() };
		const field = (fieldname, label, fieldtype, extra) => ({
			fieldname,
			label,
			fieldtype,
			default: row[fieldname],
			...extra,
		});
		const dialog = new frappe.ui.Dialog({
			title: item ? this.esc(item.item_name) : __("Add Item"),
			fields: [
				field("item_name", __("Item"), "Data", { reqd: 1 }),
				field("urdu_name", __("Urdu Name"), "Data"),
				field("pack_weight", __("Weight per Pack"), "Data", { default: this.exact(row.pack_weight) }),
				field("weight_unit", __("Weight Unit"), "Select", { options: "Kg\nPieces" }),
				field("supplier_name", __("Supplier"), "Data"),
				field("supplier_2", __("Supplier 2"), "Data"),
				field("supplier_3", __("Supplier 3"), "Data"),
				field("opening_qty", __("Opening Stock"), "Data", { default: this.exact(row.opening_qty) }),
				field("opening_date", __("Opening Date"), "Date", { reqd: 1 }),
				item && field("disabled", __("Disabled"), "Check"),
			].filter(Boolean),
			primary_action_label: __("Save"),
			primary_action: () => {
				const values = { name: item ? item.name : undefined };
				dialog.fields.forEach((f) => (values[f.fieldname] = dialog.get_value(f.fieldname)));
				values.pack_weight = this.read_input(dialog.fields_dict.pack_weight.$input);
				values.opening_qty = this.read_input(dialog.fields_dict.opening_qty.$input, true);
				if (values.pack_weight === null || values.opening_qty === null) return;
				this.call("save_item", { values }, true).then(() => {
					dialog.hide();
					frappe.show_alert({ message: __("Item saved."), indicator: "green" });
					this.load_context().then(() => this.refresh());
				});
			},
		});
		dialog.show();
	}

	// ---------- import ----------
	import_workbook() {
		let content = null;
		const dialog = new frappe.ui.Dialog({
			title: __("Import Stock Count Workbook"),
			size: "large",
			fields: [
				{
					fieldname: "file",
					fieldtype: "HTML",
					options: `<div class="form-group"><label class="control-label">${__(
						"Workbook (.xlsx)"
					)}</label><input type="file" accept=".xlsx" class="form-control sr-xlsx">
						<p class="help-box small text-muted">${__(
							"Reads the Stock Count, Urdu Names, Suppliers and production sheets. Nothing is saved until you press Import."
						)}</p></div>`,
				},
				{ fieldname: "summary", fieldtype: "HTML" },
			],
			primary_action_label: __("Import"),
			primary_action: () => {
				if (!content) return;
				dialog.get_primary_btn().prop("disabled", true);
				this.call("run_import", { content }, true).then(
					(r) => {
						dialog.hide();
						frappe.msgprint(
							__("Imported {0} items, {1} daily entries and {2} production entries.", [
								r.new_items,
								r.movements,
								r.production,
							])
						);
						this.load_context().then(() => this.refresh());
					},
					() => dialog.get_primary_btn().prop("disabled", false)
				);
			},
		});
		const line = (text, names, warn) =>
			`<li class="${warn ? "text-warning" : ""}">${text}${
				names && names.length
					? `<div class="small text-muted">${this.esc(names.join(", "))}</div>`
					: ""
			}</li>`;
		const preview = () => {
			const file_content = content;
			dialog.get_primary_btn().prop("disabled", true);
			dialog.fields_dict.summary.$wrapper.empty();
			this.call("preview_import", { content }, true).then((p) => {
				if (file_content !== content) return;
				const lines = [
					line(__("Items: {0} found, {1} new", [p.items, p.new_items])),
					line(
						__("Daily issued and received: {0} entries ({1} to {2})", [
							p.movements,
							p.from_date ? this.user_date(p.from_date) : "-",
							p.to_date ? this.user_date(p.to_date) : "-",
						])
					),
					line(__("Production entries: {0}", [p.production])),
				];
				if (p.skipped) lines.push(line(__("{0} entries are already in Kordalo", [p.skipped])));
				if (p.pieces.length) {
					lines.push(line(__("Counted in pieces, so no total weight"), p.pieces));
				}
				if (p.corrections.length) {
					lines.push(
						line(
							__("The sheet's balance was changed by hand; kept as a recount"),
							p.corrections,
							true
						)
					);
				}
				if (p.negative.length) {
					lines.push(line(__("Less than zero in the sheet; please recount"), p.negative, true));
				}
				if (p.no_weight.length) lines.push(line(__("No weight in the sheet"), p.no_weight, true));
				if (p.unfinished.length) {
					lines.push(line(__("Raw weight without a finished weight"), p.unfinished, true));
				}
				if (p.future) {
					lines.push(
						line(__("{0} entries are dated after today and are left out", [p.future]), null, true)
					);
				}
				if (p.problems.length) lines.push(line(__("Please check in the sheet"), p.problems, true));
				dialog.fields_dict.summary.$wrapper.html(
					`<div class="sr-section"><h5>${__("What will happen")}</h5><ul>${lines.join(
						""
					)}</ul></div>`
				);
				dialog.get_primary_btn().prop("disabled", !(p.new_items || p.movements || p.production));
			});
		};
		dialog.get_primary_btn().prop("disabled", true);
		dialog.$wrapper.find(".sr-xlsx").on("change", (e) => {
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
}
