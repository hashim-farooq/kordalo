// The "Help" tab on every desk screen: ask the assistant without leaving the page.
// It tells the assistant which screen you are on, so "how do I add a discount here?" just works.
(() => {
	const STORE = "kordalo-help-chat";
	const MAX_HISTORY = 6;
	// frappe.call returns a jQuery promise, which has no .finally(); a real Promise has, so the
	// "Thinking…" bubble always clears once the answer (or an error) arrives.
	const api = (method, args, type) =>
		Promise.resolve(
			frappe.call({ method: `kordalo_help.api.${method}`, args, type: type || "GET" })
		).then((r) => r.message);
	const esc = (text) => frappe.utils.escape_html(text == null ? "" : String(text));

	function screen_name() {
		const route = frappe.get_route() || [];
		const [view, name] = route;
		if (view === "Form") return `${__(name)} form${window.cur_frm && cur_frm.is_new() ? " (new)" : ""}`;
		if (view === "List") return `${__(name)} list`;
		if (view === "query-report") return `${__(name)} report`;
		if (view === "Tree") return `${__(name)} tree`;
		if (view === "point-of-sale") return "Point of Sale";
		if (view === "help") return "Help";
		if (view === "trader-desk") {
			const tab = $(".td-tab.active, .nav-link.active").first().text().trim();
			return tab ? `Trader Desk, ${tab} tab` : "Trader Desk";
		}
		if (view === "Workspaces") return name ? `${__(name)} area` : "apps screen";
		// The router may not have resolved yet: fall back to the address, e.g. /desk/sales-invoice/new.
		const path = location.pathname.replace(/^\/(desk|app)\/?/, "").replace(/\/$/, "");
		if (!path) return "apps screen";
		const words = path.split("/").map((part) => decodeURIComponent(part).replace(/-/g, " "));
		return words[1] === "new" ? `${words[0]} form (new)` : words.join(" ");
	}

	class HelpWidget {
		constructor() {
			this.messages = this.load();
			this.status = null;
			this.$tab = $(
				`<button class="kh-tab" type="button" aria-label="${__("Ask for help")}">${__(
					"Help"
				)}</button>`
			).appendTo(document.body);
			this.$panel = $(`
				<aside class="kh-panel" role="dialog" aria-label="${__("Kordalo Help")}" hidden>
					<header class="kh-panel-head">
						<strong>${__("Kordalo Help")}</strong>
						<span class="kh-panel-screen"></span>
						<a class="kh-panel-guides" href="/app/help">${__("All guides")}</a>
						<button class="kh-panel-close" type="button" aria-label="${__("Close")}">×</button>
					</header>
					<div class="kh-panel-log" aria-live="polite"></div>
					<form class="kh-panel-form">
						<textarea rows="2" placeholder="${__("Ask how to do something, in English or Roman Urdu…")}"></textarea>
						<div class="kh-panel-row">
							<span class="kh-panel-foot"></span>
							<button class="btn btn-primary btn-sm" type="submit">${__("Ask")}</button>
						</div>
					</form>
				</aside>`).appendTo(document.body);
			this.$log = this.$panel.find(".kh-panel-log");
			this.$input = this.$panel.find("textarea");
			this.$tab.on("click", () => this.toggle(true));
			this.$panel.find(".kh-panel-close").on("click", () => this.toggle(false));
			this.$panel.find("form").on("submit", (e) => {
				e.preventDefault();
				this.ask();
			});
			this.$input.on("keydown", (e) => {
				if (e.key === "Enter" && !e.shiftKey) {
					e.preventDefault();
					this.ask();
				}
			});
			this.update_visibility();
			frappe.router && frappe.router.on("change", () => this.update_visibility());
		}

		load() {
			try {
				return JSON.parse(sessionStorage.getItem(STORE) || "[]");
			} catch (e) {
				return [];
			}
		}

		save() {
			try {
				sessionStorage.setItem(STORE, JSON.stringify(this.messages.slice(-MAX_HISTORY * 2)));
			} catch (e) {
				// Storage may be unavailable (private window); the chat still works for this page.
			}
		}

		update_visibility() {
			const on_help_page = (frappe.get_route() || [])[0] === "help";
			this.$tab.toggle(!on_help_page);
			if (on_help_page) this.toggle(false);
			this.$panel.find(".kh-panel-screen").text(screen_name());
		}

		toggle(open) {
			this.$panel.prop("hidden", !open);
			this.$tab.attr("aria-expanded", String(open));
			if (!open) return;
			this.$panel.find(".kh-panel-screen").text(screen_name());
			if (!this.status) {
				api("status").then((status) => {
					this.status = status;
					this.render();
				});
			}
			this.render();
			setTimeout(() => this.$input.trigger("focus"), 50);
		}

		render() {
			if (!this.messages.length) {
				const off = this.status && !this.status.enabled;
				this.$log.html(
					`<p class="kh-panel-hint">${
						off
							? __(
									"The assistant is off right now. Type a few words and I'll find the right guide."
							  )
							: __("Ask anything about using Kordalo, e.g. “how do I record a sale on credit?”")
					}</p>`
				);
			} else {
				this.$log.html(this.messages.map((m) => this.render_message(m)).join(""));
				this.$log.scrollTop(this.$log.get(0).scrollHeight);
			}
			const left = this.status && this.status.enabled ? this.status.remaining : null;
			this.$panel
				.find(".kh-panel-foot")
				.text(left == null ? "" : __("{0} questions left today", [left]));
		}

		render_message(m) {
			if (m.role === "user") return `<div class="kh-bubble kh-user">${esc(m.content)}</div>`;
			if (m.role === "pending")
				return `<div class="kh-bubble kh-bot kh-muted">${__("Thinking…")}</div>`;
			if (m.role === "error") return `<div class="kh-bubble kh-error">${esc(m.content)}</div>`;
			const sources = (m.sources || [])
				.map(
					(s) =>
						`<a href="/app/help/${encodeURI(s.path)}${
							s.anchor ? "#" + encodeURIComponent(s.anchor) : ""
						}">${esc(s.title)}</a>`
				)
				.join(" · ");
			// answer_html is rendered and sanitized on the server.
			return `<div class="kh-bubble kh-bot">${m.html || esc(m.content)}${
				sources ? `<div class="kh-panel-sources">${__("Guide")}: ${sources}</div>` : ""
			}</div>`;
		}

		ask() {
			const question = (this.$input.val() || "").trim();
			if (!question || this.busy) return;
			if (this.status && !this.status.enabled) return this.search(question);
			const history = this.messages
				.filter((m) => m.role === "user" || m.role === "assistant")
				.slice(-MAX_HISTORY)
				.map((m) => ({ role: m.role, content: m.content }));
			this.messages.push({ role: "user", content: question }, { role: "pending" });
			this.$input.val("");
			this.busy = true;
			this.render();
			api("ask", { question, history: JSON.stringify(history), screen: screen_name() }, "POST")
				.then((r) => {
					this.messages = this.messages.filter((m) => m.role !== "pending");
					if (r.error === "unavailable") {
						this.status = { ...(this.status || {}), enabled: false };
						this.messages.pop();
						return this.search(question);
					}
					this.messages.push(
						r.error
							? { role: "error", content: r.message }
							: {
									role: "assistant",
									content: r.answer,
									html: r.answer_html,
									sources: r.sources,
							  }
					);
					this.status = { ...(this.status || {}), enabled: r.enabled, remaining: r.remaining };
				})
				.catch(() => {
					this.messages = this.messages.filter((m) => m.role !== "pending");
					this.messages.push({
						role: "error",
						content: __("Something went wrong. Please try again."),
					});
				})
				.finally(() => {
					this.busy = false;
					this.save();
					this.render();
				});
		}

		search(question) {
			this.messages.push({ role: "user", content: question });
			this.$input.val("");
			api("search", { query: question }).then((results) => {
				const found = (results || []).slice(0, 4);
				this.messages.push({
					role: "assistant",
					content: "",
					html: found.length
						? `<p>${__("These guides should help:")}</p>`
						: `<p>${__("No guide matched. Try other words, or open All guides.")}</p>`,
					sources: found.map((r) => ({
						path: r.path,
						title: r.heading ? `${r.title} › ${r.heading}` : r.title,
						anchor: r.anchor,
					})),
				});
				this.save();
				this.render();
			});
		}
	}

	$(document).on("app_ready", () => {
		if (frappe.session && frappe.session.user !== "Guest" && !window.kordalo_help_widget) {
			window.kordalo_help_widget = new HelpWidget();
		}
	});
})();
