const KH_API = "kordalo_help.api.";
const KH_MAX_HISTORY = 12;
const KH_STREAM_EVENT = "kordalo_help_answer";

frappe.pages["help"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Help"),
		single_column: true,
	});
	wrapper.kordalo_help = new KordaloHelp(wrapper);
};

frappe.pages["help"].on_page_show = function (wrapper) {
	wrapper.kordalo_help && wrapper.kordalo_help.sync_route();
};

class KordaloHelp {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.page = wrapper.page;
		this.groups = [];
		this.current_path = null;
		this.messages = [];
		this.status = { enabled: false, remaining: 0 };
		this.$body = $(`
			<div class="kordalo-help">
				<aside class="kh-nav">
					<div class="kh-search"></div>
					<div class="kh-results"></div>
					<div class="kh-groups"><div class="kh-muted">${__("Loading guides…")}</div></div>
				</aside>
				<main class="kh-content"></main>
				<section class="kh-chat">
					<div class="kh-chat-head">
						<div class="kh-chat-title">${__("Ask the assistant")}</div>
						<a class="kh-questions-link" href="/app/help-question" hidden>${__("Questions people asked")}</a>
						<button class="btn btn-xs btn-default kh-clear">${__("Clear")}</button>
					</div>
					<div class="kh-chat-log"></div>
					<div class="kh-chat-form"></div>
					<div class="kh-chat-foot kh-muted"></div>
				</section>
			</div>
		`).appendTo(this.page.main);
		this.make_search();
		this.make_chat();
		this.bind_links();
		this.render_welcome();
		this.load_guides().then(() => this.sync_route());
		this.load_status();
		frappe.router.on("change", () => {
			if (frappe.get_route()[0] === "help") this.sync_route();
		});
		// The answer so far while the assistant writes (kordalo_help.api.ask, stream_id).
		if (frappe.realtime) frappe.realtime.on(KH_STREAM_EVENT, (data) => this.show_progress(data));
	}

	show_progress(data) {
		const pending = this.messages.find((m) => m.role === "pending");
		if (!pending || !data || !pending.stream_id || data.id !== pending.stream_id) return;
		pending.text = typeof data.text === "string" ? data.text : "";
		pending.looking_up = data.looking_up || ""; // "data" or "guides"
		const $log = this.$body.find(".kh-chat-log");
		const $pending = $log.find(".kh-pending");
		if (!$pending.length) return;
		$pending.replaceWith(this.render_message(pending));
		$log.scrollTop($log.get(0).scrollHeight);
	}

	// frappe.call returns a jQuery promise, which has no .finally(); a real Promise has, so the
	// "Thinking…" message always clears once the answer (or an error) arrives.
	call(method, args, type) {
		return Promise.resolve(
			frappe.call({ method: KH_API + method, args: args || {}, type: type || "GET" })
		).then((r) => r.message);
	}

	esc(value) {
		return frappe.utils.escape_html(value == null ? "" : String(value));
	}

	guide_link(path, label, anchor, extra_class) {
		const href = `/app/help/${path}${anchor ? "#" + encodeURIComponent(anchor) : ""}`;
		return `<a class="${extra_class || ""}" href="${this.esc(href)}" data-guide="${this.esc(
			path
		)}" data-anchor="${this.esc(anchor || "")}">${label}</a>`;
	}

	// ---------- navigation ----------
	load_guides() {
		return this.call("list_guides").then((groups) => {
			this.groups = groups || [];
			this.render_groups();
			if (!this.current_path) this.render_welcome();
		});
	}

	render_groups() {
		const $groups = this.$body.find(".kh-groups");
		if (!this.groups.length) {
			$groups.html(`<div class="kh-muted">${__("No guides are available yet.")}</div>`);
			return;
		}
		$groups.html(
			this.groups
				.map(
					(group) => `
					<div class="kh-group">
						<div class="kh-group-label">${this.esc(group.label)}</div>
						${group.guides.map((g) => this.guide_link(g.path, this.esc(g.title), "", "kh-guide-link")).join("")}
					</div>`
				)
				.join("")
		);
		this.mark_active();
	}

	mark_active() {
		this.$body.find(".kh-guide-link").each((_, el) => {
			$(el).toggleClass("active", $(el).attr("data-guide") === this.current_path);
		});
	}

	route_path() {
		const route = frappe.get_route() || [];
		if (route[0] !== "help") return null;
		if (route.length >= 3) return `${route[1]}/${route[2]}`;
		const options = frappe.route_options || {};
		const params = new URLSearchParams(window.location.search);
		return options.guide || params.get("guide") || null;
	}

	sync_route() {
		const path = this.route_path();
		const anchor = decodeURIComponent((window.location.hash || "").replace(/^#/, ""));
		if (!path) {
			if (this.current_path) {
				this.current_path = null;
				this.render_welcome();
				this.mark_active();
			}
			return;
		}
		if (path === this.current_path) {
			this.scroll_to(anchor);
			return;
		}
		this.show_guide(path, anchor);
	}

	open(path, anchor) {
		const [area, slug] = String(path).split("/");
		this.pending_anchor = anchor || "";
		if (this.current_path === path) {
			this.scroll_to(anchor);
			return;
		}
		frappe.set_route("help", area, slug);
	}

	show_guide(path, anchor) {
		this.current_path = path;
		this.mark_active();
		const $content = this.$body.find(".kh-content");
		$content.html(`<div class="kh-muted">${__("Loading…")}</div>`);
		this.call("get_guide", { path })
			.then((guide) => {
				if (this.current_path !== path) return;
				this.current_path = guide.path;
				this.page.set_title(guide.title);
				$content.html(`
					<div class="kh-guide">
						<div class="kh-crumbs">
							<a class="kh-home" href="/app/help">${__("Help")}</a>
							<span>/</span><span>${this.esc(guide.area_label)}</span>
						</div>
						<h1 class="kh-guide-title">${this.esc(guide.title)}</h1>
						${guide.summary ? `<p class="kh-summary">${this.esc(guide.summary)}</p>` : ""}
						<div class="kh-guide-body">${guide.html}</div>
					</div>`);
				this.mark_active();
				this.scroll_to(anchor || this.pending_anchor);
				this.pending_anchor = "";
			})
			.catch(() => {
				if (this.current_path !== path) return;
				$content.html(`
					<div class="kh-empty">
						<p>${__("This guide was not found or is not available to you.")}</p>
						<a class="kh-home" href="/app/help">${__("Back to Help")}</a>
					</div>`);
			});
	}

	scroll_to(anchor) {
		const $content = this.$body.find(".kh-content");
		const target = anchor ? $content.find(`[id="${CSS.escape(anchor)}"]`).get(0) : null;
		(target || $content.get(0)).scrollIntoView({ behavior: "smooth", block: "start" });
	}

	render_welcome() {
		this.page.set_title(__("Help"));
		const first = (this.groups[0] && this.groups[0].guides.slice(0, 6)) || [];
		this.$body.find(".kh-content").html(`
			<div class="kh-welcome">
				<h2>${__("How can we help?")}</h2>
				<p class="kh-muted">${__("Pick a guide on the left, search for a task, or ask the assistant a question.")}</p>
				${
					first.length
						? `<div class="kh-cards">${first
								.map(
									(g) => `
									<div class="kh-card">
										${this.guide_link(g.path, this.esc(g.title), "", "kh-card-title")}
										<div class="kh-muted">${this.esc(g.summary)}</div>
									</div>`
								)
								.join("")}</div>`
						: ""
				}
			</div>`);
	}

	bind_links() {
		this.$body.on("click", "a[data-guide]", (e) => {
			e.preventDefault();
			e.stopPropagation();
			const $a = $(e.currentTarget);
			this.open($a.attr("data-guide"), $a.attr("data-anchor"));
		});
		this.$body.on("click", "a.kh-home", (e) => {
			e.preventDefault();
			e.stopPropagation();
			frappe.set_route("help");
		});
		this.$body.on("click", ".kh-guide-body a[href^='#']", (e) => {
			e.preventDefault();
			e.stopPropagation();
			this.scroll_to(decodeURIComponent($(e.currentTarget).attr("href").slice(1)));
		});
	}

	// ---------- search ----------
	make_search() {
		this.search_control = frappe.ui.form.make_control({
			parent: this.$body.find(".kh-search"),
			df: {
				fieldtype: "Data",
				fieldname: "help_search",
				placeholder: __("Search the guides"),
			},
			render_input: true,
		});
		this.search_control.$input.attr("type", "search");
		this.search_control.$input.on(
			"input",
			frappe.utils.debounce(() => this.run_search(), 250)
		);
	}

	run_search() {
		const query = (this.search_control.get_input_value() || "").trim();
		const $results = this.$body.find(".kh-results");
		const $groups = this.$body.find(".kh-groups");
		if (query.length < 2) {
			$results.empty();
			$groups.show();
			return;
		}
		this.call("search", { query }).then((results) => {
			if ((this.search_control.get_input_value() || "").trim() !== query) return;
			$groups.hide();
			if (!results || !results.length) {
				$results.html(`<div class="kh-muted">${__("No guides match your search.")}</div>`);
				return;
			}
			$results.html(
				results
					.map(
						(r) => `
						<div class="kh-result">
							${this.guide_link(
								r.path,
								`<span class="kh-result-title">${this.esc(r.title)}</span>${
									r.heading
										? `<span class="kh-result-heading">${this.esc(r.heading)}</span>`
										: ""
								}`,
								r.anchor
							)}
							<div class="kh-result-meta">${this.esc(r.area)}</div>
							<div class="kh-result-snippet">${this.esc(r.snippet)}</div>
						</div>`
					)
					.join("")
			);
		});
	}

	// ---------- assistant ----------
	make_chat() {
		const $form = this.$body.find(".kh-chat-form");
		this.question_control = frappe.ui.form.make_control({
			parent: $form,
			df: {
				fieldtype: "Small Text",
				fieldname: "help_question",
				placeholder: __("Type your question, e.g. How do I record a quick sale?"),
			},
			render_input: true,
		});
		this.question_control.$input.attr("maxlength", 1000).css("height", "80px");
		this.question_control.$input.on("keydown", (e) => {
			if (e.key === "Enter" && !e.shiftKey) {
				e.preventDefault();
				this.ask();
			}
		});
		this.$ask = $(`<button class="btn btn-primary btn-sm kh-ask">${__("Ask")}</button>`)
			.appendTo($form)
			.on("click", () => this.ask());
		this.$body.find(".kh-clear").on("click", () => {
			this.messages = [];
			this.render_chat();
		});
		const $log = this.$body.find(".kh-chat-log");
		$log.on("click", ".kh-suggestion", (e) => {
			this.question_control.$input.val($(e.currentTarget).text());
			this.ask();
		});
		// "Did this help?" under each answer (same as the Help tab).
		$log.on("click", ".kh-feedback-up", (e) => this.send_feedback(e, true));
		$log.on("click", ".kh-feedback-down", (e) => {
			const message = this.message_for(e);
			if (!message) return;
			message.feedback = "note";
			this.render_chat();
			$log.find(".kh-feedback-note").last().trigger("focus");
		});
		$log.on("click", ".kh-feedback-send", (e) => this.send_feedback(e, false));
		// Keep what they typed, so a redraw (a new question or answer) doesn't wipe it.
		$log.on("input", ".kh-feedback-note", (e) => {
			const message = this.message_for(e);
			if (message) message.note = e.target.value;
		});
		$log.on("keydown", ".kh-feedback-note", (e) => {
			if (e.key === "Enter") {
				e.preventDefault();
				this.send_feedback(e, false);
			}
		});
		this.render_chat();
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
		this.render_chat();
		this.call(
			"feedback",
			{ question_id: message.question_id, helpful: helpful ? 1 : 0, note },
			"POST"
		).catch(() => {
			message.feedback = before === "note" ? "note" : null;
			this.render_chat();
		});
	}

	render_feedback(message, i) {
		if (!message.question_id) return "";
		if (message.feedback === "sent")
			return `<div class="kh-feedback kh-muted">${__("Thanks, this helps improve the guides.")}</div>`;
		if (message.feedback === "note")
			return `<div class="kh-feedback" data-index="${i}">
				<input class="kh-feedback-note" type="text" maxlength="500" aria-label="${__(
					"What were you trying to do?"
				)}" placeholder="${__(
				"What were you trying to do? (optional; the owner and your Kordalo provider see it)"
			)}" value="${this.esc(message.note || "")}">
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

	load_status() {
		return this.call("status").then((status) => {
			this.status = status || { enabled: false };
			this.render_chat();
		});
	}

	render_chat() {
		const $log = this.$body.find(".kh-chat-log");
		const enabled = !!this.status.enabled;
		this.$body.find(".kh-questions-link").prop("hidden", !this.status.sees_questions);
		this.$body.find(".kh-chat-form").toggle(enabled);
		this.$body.find(".kh-clear").toggle(enabled && this.messages.length > 0);
		if (!enabled) {
			$log.html(
				`<div class="kh-chat-off">${__(
					"The assistant is not available right now. You can still search and read the guides."
				)}</div>`
			);
			this.$body.find(".kh-chat-foot").empty();
			return;
		}
		if (!this.messages.length) {
			$log.html(
				`<div class="kh-muted">${__(
					"Ask how to do something in Kordalo, or about your business. Answers come from the guides and your own data. I can look up sales, purchases, profit, cash, balances, stock and documents your role can see (to write the answer, what I looked up goes to Anthropic, the AI provider). Your questions are kept so the owner can improve the guides. Questions the guides don't cover, and answers you mark 👎, also go to your Kordalo provider (the question, the screen, any message on it and your note), without your name."
				)}</div>${this.render_suggestions()}`
			);
		} else {
			$log.html(this.messages.map((m, i) => this.render_message(m, i)).join(""));
			$log.scrollTop($log.get(0).scrollHeight);
		}
		this.$body.find(".kh-chat-foot").text(__("{0} questions left today", [this.status.remaining || 0]));
	}

	// A few questions that fit the person's job (kordalo_help.suggestions); clicking one asks it.
	render_suggestions() {
		const questions = this.status.suggestions || [];
		if (!questions.length) return "";
		return `<div class="kh-suggestions">${questions
			.map((q) => `<button class="kh-suggestion" type="button">${this.esc(q)}</button>`)
			.join("")}</div>`;
	}

	// What the bubble says before the answer starts.
	waiting_text(looking_up) {
		if (looking_up === "guides") return __("Reading the guides…");
		return looking_up ? __("Checking your data…") : __("Thinking…");
	}

	render_message(message, i) {
		if (message.role === "user") {
			return `<div class="kh-msg kh-msg-user">${this.esc(message.content)}</div>`;
		}
		if (message.role === "error") {
			return `<div class="kh-msg kh-msg-error">${this.esc(message.content)}</div>`;
		}
		if (message.role === "pending") {
			// Plain text while it is written; the full answer replaces it, formatted.
			if (message.text) {
				return `<div class="kh-msg kh-msg-assistant kh-pending kh-streaming">${this.esc(
					message.text
				)}</div>`;
			}
			return `<div class="kh-msg kh-msg-assistant kh-muted kh-pending">${this.waiting_text(
				message.looking_up
			)}</div>`;
		}
		const sources = (message.sources || []).length
			? `<div class="kh-sources"><span class="kh-muted">${__(
					"From the guides:"
			  )}</span>${message.sources
					.map((s) =>
						this.guide_link(
							s.path,
							this.esc(s.title) + (s.heading ? ` <span>› ${this.esc(s.heading)}</span>` : ""),
							s.anchor,
							"kh-source"
						)
					)
					.join("")}</div>`
			: "";
		return `<div class="kh-msg kh-msg-assistant">${message.html}${sources}${this.render_feedback(
			message,
			i
		)}</div>`;
	}

	ask() {
		if (this.busy) return;
		const question = (this.question_control.get_input_value() || "").trim();
		if (!question) return;
		const history = this.messages
			.filter((m) => m.role === "user" || m.role === "assistant")
			.slice(-KH_MAX_HISTORY)
			.map((m) => ({ role: m.role, content: m.content }));
		const stream_id = "kh" + Math.random().toString(36).slice(2, 12) + Date.now().toString(36);
		this.messages.push({ role: "user", content: question });
		this.messages.push({ role: "pending", stream_id });
		this.question_control.set_input("");
		this.busy = true;
		this.$ask.prop("disabled", true);
		this.render_chat();
		this.call("ask", { question, history: JSON.stringify(history), stream_id }, "POST")
			.then((r) => {
				this.messages = this.messages.filter((m) => m.role !== "pending");
				if (r.error) {
					this.messages.push({ role: "error", content: r.message });
				} else {
					this.messages.push({
						role: "assistant",
						content: r.answer,
						html: r.answer_html,
						sources: r.sources,
						question_id: r.question_id || null,
					});
				}
				this.status.remaining = r.remaining;
				this.status.enabled = r.enabled || r.error === "rate_limited";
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
				this.$ask.prop("disabled", false);
				this.messages = this.messages.slice(-KH_MAX_HISTORY * 2);
				this.render_chat();
			});
	}
}
