// The "Help" tab on every desk screen: ask the assistant without leaving the page.
// It tells the assistant which screen you are on, so "how do I add a discount here?" just works,
// and it can explain the last error Kordalo showed you.
(() => {
	const STORE = "kordalo-help-chat";
	const MAX_HISTORY = 6;
	// An error or warning older than this is no longer offered with a question.
	const ERROR_FRESH_MS = 10 * 60 * 1000;
	const MAX_ERROR_CHARS = 600;
	// frappe.call returns a jQuery promise, which has no .finally(); a real Promise has, so the
	// "Thinking…" bubble always clears once the answer (or an error) arrives.
	const api = (method, args, type) =>
		Promise.resolve(
			frappe.call({ method: `kordalo_help.api.${method}`, args, type: type || "GET" })
		).then((r) => r.message);
	const esc = (text) => frappe.utils.escape_html(text == null ? "" : String(text));
	// While the assistant writes, the server sends the answer so far as "kordalo_help_answer"
	// realtime events, tagged with the id this tab chose for the question (kordalo_help.api.ask).
	const STREAM_EVENT = "kordalo_help_answer";
	// What the bubble says before the answer starts.
	const waiting_text = (looking_up) => {
		if (looking_up === "guides") return __("Reading the guides…");
		return looking_up ? __("Checking your data…") : __("Thinking…");
	};
	const new_stream_id = () => "kh" + Math.random().toString(36).slice(2, 12) + Date.now().toString(36);

	// The last red or orange message Kordalo showed: { text, at }. It is sent only with the next
	// question, and the person sees it in the panel and can remove it first.
	let last_error = null;
	// The Help request whose handlers are running right now. Frappe shows a request's error message
	// while that request settles, so messages shown meanwhile are Help's own, not the person's.
	let help_request_settling = null;

	function plain_text(html) {
		// A DOMParser document is inert: no scripts run and no images load.
		const doc = new DOMParser().parseFromString(String(html == null ? "" : html), "text/html");
		// textContent runs lines and list items together ("Missing Fields" is "...saving:<br><br>
		// <ul><li>Customer</li>..."), so mark them first.
		doc.body.querySelectorAll("br").forEach((br) => br.replaceWith(" "));
		doc.body.querySelectorAll("li").forEach((li) => li.prepend(" • "));
		doc.body
			.querySelectorAll("p, div, tr, td, th, ul, ol, table, h1, h2, h3, h4, h5, h6")
			.forEach((el) => el.append(" "));
		return (doc.body.textContent || "").replace(/\s+/g, " ").trim();
	}

	function remember_error(message, title, indicator) {
		if (!["red", "orange"].includes(String(indicator || "").toLowerCase())) return;
		if (help_request_settling) return; // Help's own failure is not the person's to explain
		const text = plain_text(message);
		if (!text) return;
		const heading = plain_text(title);
		const full = heading && !text.startsWith(heading) ? `${heading}: ${text}` : text;
		last_error = { text: full.slice(0, MAX_ERROR_CHARS), at: Date.now() };
		const widget = window.kordalo_help_widget;
		if (widget) {
			// Whether the assistant is on decides if the message is offered at all.
			if (widget.status) widget.render_error();
			else widget.load_status().then(() => widget.render_error());
			setTimeout(() => widget.render_error(), ERROR_FRESH_MS + 50);
		}
	}

	function watch_help_requests() {
		// jQuery fires ajaxSend inside $.ajax, before frappe.call attaches its own handlers, so this
		// callback runs first when a Help request settles, and Frappe's handlers (which show its
		// messages) run right after it.
		$(document).on("ajaxSend", (event, xhr, settings) => {
			if (!String((settings && settings.url) || "").includes("/api/method/kordalo_help.api.")) return;
			xhr.always(() => {
				help_request_settling = xhr;
				// Fallback only: the ajaxSuccess/ajaxError handler below normally clears it first.
				Promise.resolve().then(() => {
					if (help_request_settling === xhr) help_request_settling = null;
				});
			});
		});
		// jQuery fires these after the request's own handlers (Frappe's included) and before
		// ajaxComplete, where Frappe runs frappe.after_ajax callbacks (e.g. an invoice's totals):
		// their messages are the person's, so the mark ends here.
		$(document).on("ajaxSuccess ajaxError", (event, xhr) => {
			if (help_request_settling === xhr) help_request_settling = null;
		});
	}

	function watch_errors() {
		watch_help_requests();
		const msgprint = frappe.msgprint;
		frappe.msgprint = function (msg, title) {
			try {
				// Same shapes frappe.msgprint accepts: an object, a JSON string, or text (blue, so ignored).
				const data = typeof msg === "string" && msg.startsWith("{") ? JSON.parse(msg) : msg;
				if ($.isPlainObject(data)) remember_error(data.message, data.title || title, data.indicator);
			} catch (e) {
				// Never let Help get in the way of Kordalo's own messages.
			}
			return msgprint.apply(this, arguments);
		};
		if (window.msgprint === msgprint) window.msgprint = frappe.msgprint;

		const show_alert = frappe.show_alert;
		frappe.show_alert = frappe.toast = function (message) {
			try {
				if ($.isPlainObject(message)) remember_error(message.message, "", message.indicator);
			} catch (e) {
				// As above.
			}
			return show_alert.apply(this, arguments);
		};
	}

	function form_state(frm) {
		if (!frm) return "";
		if (frm.is_new()) return " (new)";
		if (frm.doc.docstatus === 1) return " (submitted)";
		if (frm.doc.docstatus === 2) return " (cancelled)";
		return frm.meta && frm.meta.is_submittable ? " (draft, not submitted)" : "";
	}

	function screen_name() {
		const route = frappe.get_route() || [];
		const [view, name] = route;
		if (view === "Form") {
			const frm = window.cur_frm && cur_frm.doctype === name ? cur_frm : null;
			return `${__(name)} form${form_state(frm)}`;
		}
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
		// A page (e.g. sales-funnel) or a route Frappe left as it was (a record the person can't open).
		// Frappe takes the app or workspace part it writes in front of the address off the route when
		// what follows is something the person can open; otherwise route[0] is that part itself (a
		// workspace word, never a record). Only route[0] and the parts named below are ever used.
		if (view) return describe_route(route);
		// The router hasn't resolved yet: the address, without that app or workspace part.
		const router = frappe.router;
		const address =
			router && typeof router.path_on_screen === "function"
				? router.path_on_screen()
				: location.pathname;
		const path = String(address || "")
			.replace(/^\/(desk|app)\/?/, "")
			.replace(/\/$/, "");
		return path ? describe_route(path.split("/")) : "apps screen";
	}

	function decode(part) {
		try {
			return decodeURIComponent(part);
		} catch (e) {
			return part; // a stray "%" (Frappe's own decoding does the same)
		}
	}

	// Never a record's name, such as a customer's: only the document type (or page), plus "new", a
	// list view's type, or the document type after "print".
	function describe_route(parts) {
		const words = parts.map((part) => decode(String(part)).replace(/-/g, " "));
		if (words[0] === "print") return words[1] ? `print ${words[1]}` : "print";
		if (words[1] === "new") return `${words[0]} form (new)`;
		if (words[1] === "view" && words[2]) return `${words[0]} ${words[2]}`;
		return words[0];
	}

	class HelpWidget {
		constructor() {
			this.messages = this.load();
			this.status = null;
			this.explain_question = __("What does this message mean, and how do I fix it?");
			const explain = __("Explain this error");
			const leave_out = __("Don't send this message");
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
						<div class="kh-panel-error" hidden>
							<div class="kh-panel-error-text"></div>
							<div class="kh-panel-error-actions">
								<button class="btn btn-default btn-xs kh-panel-error-explain" type="button">${explain}</button>
								<button class="kh-panel-error-remove" type="button" aria-label="${leave_out}" title="${leave_out}">×</button>
							</div>
						</div>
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
			this.$panel.find(".kh-panel-error-explain").on("click", () => {
				// The message may have expired since the box was drawn: then just hide the box.
				if (!this.fresh_error()) return this.render_error();
				this.$input.val(this.explain_question);
				this.ask();
			});
			this.$panel.find(".kh-panel-error-remove").on("click", () => {
				last_error = null;
				this.render_error();
				this.$input.trigger("focus");
			});
			this.$log.on("click", ".kh-suggestion", (e) => {
				this.$input.val($(e.currentTarget).text());
				this.ask();
			});
			// "Did this help?" under each answer: it tells the owner which answers need a better guide.
			this.$log.on("click", ".kh-feedback-up", (e) => this.send_feedback(e, true));
			this.$log.on("click", ".kh-feedback-down", (e) => {
				const message = this.message_for(e);
				if (!message) return;
				message.feedback = "note";
				this.save();
				this.render();
				this.$log.find(".kh-feedback-note").last().trigger("focus");
			});
			this.$log.on("click", ".kh-feedback-send", (e) => this.send_feedback(e, false));
			// Keep what they typed, so a redraw (a new question or answer) doesn't wipe it.
			this.$log.on("input", ".kh-feedback-note", (e) => {
				const message = this.message_for(e);
				if (message) message.note = e.target.value;
			});
			this.$log.on("keydown", ".kh-feedback-note", (e) => {
				if (e.key === "Enter") {
					e.preventDefault();
					this.send_feedback(e, false);
				}
			});
			this.update_visibility();
			frappe.router && frappe.router.on("change", () => this.update_visibility());
			if (frappe.realtime) frappe.realtime.on(STREAM_EVENT, (data) => this.show_progress(data));
		}

		// The answer so far, shown in the "Thinking…" bubble until the full answer arrives.
		show_progress(data) {
			const pending = this.messages.find((m) => m.role === "pending");
			if (!pending || !data || !pending.stream_id || data.id !== pending.stream_id) return;
			pending.text = typeof data.text === "string" ? data.text : "";
			pending.looking_up = data.looking_up || ""; // "data" or "guides"
			const $pending = this.$log.find(".kh-pending");
			if (!$pending.length) return;
			$pending.replaceWith(this.render_message(pending));
			this.$log.scrollTop(this.$log.get(0).scrollHeight);
		}

		// The chat is kept for this tab and this person only: after a logout, the next person to log
		// in on the tab must not see it (answers can hold the balances and sales their role can see).
		load() {
			try {
				const kept = JSON.parse(sessionStorage.getItem(STORE) || "null");
				if (kept && kept.user === frappe.session.user && Array.isArray(kept.messages))
					return kept.messages;
				sessionStorage.removeItem(STORE);
			} catch (e) {
				// Storage may be unavailable, or hold something else.
			}
			return [];
		}

		save() {
			try {
				// A question still waiting for its answer is not kept: after a reload it never comes.
				const kept = this.messages.filter((m) => m.role !== "pending");
				sessionStorage.setItem(
					STORE,
					JSON.stringify({ user: frappe.session.user, messages: kept.slice(-MAX_HISTORY * 2) })
				);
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
			if (!this.status) this.load_status().then(() => this.render());
			this.render();
			setTimeout(() => this.$input.trigger("focus"), 50);
		}

		// Asks the server once whether the assistant is on (and how many questions are left).
		load_status() {
			if (this.status) return Promise.resolve(this.status);
			if (!this.status_request) {
				this.status_request = api("status")
					.then((status) => (this.status = status))
					.catch(() => null) // tried again on the next error or the next open
					.finally(() => (this.status_request = null));
			}
			return this.status_request;
		}

		fresh_error() {
			// Only offered while the assistant is known to be on: with it off there is nobody to ask.
			const enabled = Boolean(this.status && this.status.enabled);
			return enabled && last_error && Date.now() - last_error.at < ERROR_FRESH_MS ? last_error : null;
		}

		render_error() {
			const error = this.fresh_error();
			this.$tab.toggleClass("kh-tab-alert", Boolean(error));
			this.$panel.find(".kh-panel-error").prop("hidden", !error);
			if (!error) return;
			const shown = error.text.length > 180 ? `${error.text.slice(0, 180)}…` : error.text;
			this.$panel
				.find(".kh-panel-error-text")
				.attr("title", error.text)
				.html(
					`${__("Kordalo showed:")} “${esc(shown)}” <span class="kh-muted">${__(
						"It is sent with your next question."
					)}</span>`
				);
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
							: __(
									"Ask anything about using Kordalo, e.g. “how do I record a sale on credit?”. If Kordalo shows you an error, I can explain it. I can look up sales, purchases, profit, cash, balances, stock and documents your role can see (to write the answer, what I looked up goes to Anthropic, the AI provider). Your questions are kept so the owner can improve the guides. Questions the guides don't cover, and answers you mark 👎, also go to your Kordalo provider (the question, the screen, any message on it and your note), without your name."
							  )
					}</p>${off ? "" : this.render_suggestions()}`
				);
			} else {
				this.$log.html(this.messages.map((m, i) => this.render_message(m, i)).join(""));
				this.$log.scrollTop(this.$log.get(0).scrollHeight);
			}
			const left = this.status && this.status.enabled ? this.status.remaining : null;
			this.$panel
				.find(".kh-panel-foot")
				.text(left == null ? "" : __("{0} questions left today", [left]));
			this.render_error();
		}

		// A few questions that fit the person's job (kordalo_help.suggestions); clicking one asks it.
		render_suggestions() {
			const questions = (this.status && this.status.suggestions) || [];
			if (!questions.length) return "";
			return `<div class="kh-suggestions">${questions
				.map((q) => `<button class="kh-suggestion" type="button">${esc(q)}</button>`)
				.join("")}</div>`;
		}

		render_feedback(m, i) {
			if (!m.question_id) return "";
			if (m.feedback === "sent")
				return `<div class="kh-feedback kh-muted">${__(
					"Thanks, this helps improve the guides."
				)}</div>`;
			if (m.feedback === "note")
				return `<div class="kh-feedback" data-index="${i}">
					<input class="kh-feedback-note" type="text" maxlength="500" aria-label="${__(
						"What were you trying to do?"
					)}" placeholder="${__(
					"What were you trying to do? (optional; the owner and your Kordalo provider see it)"
				)}" value="${esc(m.note || "")}">
					<button class="btn btn-default btn-xs kh-feedback-send" type="button">${__("Send")}</button>
				</div>`;
			return `<div class="kh-feedback" data-index="${i}">
				<span class="kh-muted">${__("Did this help?")}</span>
				<button class="kh-feedback-up" type="button" aria-label="${__("Yes, it helped")}" title="${__(
				"Yes, it helped"
			)}">👍</button>
				<button class="kh-feedback-down" type="button" aria-label="${__("No, it didn't help")}" title="${__(
				"No, it didn't help"
			)}">👎</button>
			</div>`;
		}

		message_for(event) {
			const index = Number($(event.target).closest(".kh-feedback").attr("data-index"));
			const message = this.messages[index];
			return message && message.role === "assistant" && message.question_id ? message : null;
		}

		send_feedback(event, helpful) {
			const message = this.message_for(event);
			if (!message || message.feedback === "sent") return;
			const note = helpful
				? ""
				: ($(event.target).closest(".kh-feedback").find(".kh-feedback-note").val() || "").trim();
			const before = message.feedback;
			message.feedback = "sent";
			this.save();
			this.render();
			api(
				"feedback",
				{ question_id: message.question_id, helpful: helpful ? 1 : 0, note },
				"POST"
			).catch(() => {
				// Not sent: offer the buttons again.
				message.feedback = before === "note" ? "note" : null;
				this.save();
				this.render();
			});
		}

		render_message(m, i) {
			if (m.role === "user") {
				const note = m.error
					? `<div class="kh-bubble-note">${__("With the message:")} “${esc(m.error)}”</div>`
					: "";
				return `<div class="kh-bubble kh-user">${esc(m.content)}${note}</div>`;
			}
			if (m.role === "pending") {
				// Plain text while it is written; the full answer replaces it, formatted.
				if (m.text)
					return `<div class="kh-bubble kh-bot kh-pending kh-streaming">${esc(m.text)}</div>`;
				return `<div class="kh-bubble kh-bot kh-muted kh-pending">${waiting_text(
					m.looking_up
				)}</div>`;
			}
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
			}${this.render_feedback(m, i)}</div>`;
		}

		ask() {
			const question = (this.$input.val() || "").trim();
			if (!question || this.busy) return;
			if (this.status && !this.status.enabled) return this.search(question);
			const history = this.messages
				.filter((m) => m.role === "user" || m.role === "assistant")
				.slice(-MAX_HISTORY)
				.map((m) => ({ role: m.role, content: m.content }));
			const error = this.fresh_error();
			last_error = null; // sent once, with this question
			const stream_id = new_stream_id();
			this.messages.push(
				{ role: "user", content: question, error: error ? error.text : "" },
				{ role: "pending", stream_id }
			);
			this.$input.val("");
			this.busy = true;
			this.render();
			api(
				"ask",
				{
					question,
					history: JSON.stringify(history),
					screen: screen_name(),
					screen_error: error ? error.text : "",
					stream_id,
				},
				"POST"
			)
				.then((r) => {
					this.messages = this.messages.filter((m) => m.role !== "pending");
					if (r.error === "unavailable") {
						this.status = { ...(this.status || {}), enabled: false };
						this.messages.pop();
						// Search the guides with the message's words too; the canned "Explain this error"
						// question itself adds nothing to a search.
						const query = !error
							? question
							: question === this.explain_question
							? error.text
							: `${question} ${error.text}`;
						return this.search(question, query);
					}
					this.messages.push(
						r.error
							? { role: "error", content: r.message }
							: {
									role: "assistant",
									content: r.answer,
									html: r.answer_html,
									sources: r.sources,
									question_id: r.question_id || null,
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

		search(question, query = question) {
			this.messages.push({ role: "user", content: question });
			this.$input.val("");
			api("search", { query }).then((results) => {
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
			watch_errors();
			window.kordalo_help_widget = new HelpWidget();
		}
	});
})();
