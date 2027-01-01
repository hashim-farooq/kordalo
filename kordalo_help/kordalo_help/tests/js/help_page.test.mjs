// Tests for the Help page's assistant (kordalo_help/page/help/help.js), in jsdom with Frappe's
// jQuery (3.7.1). Requests go through a real $.ajax answered in-process by a jQuery transport, and
// frappe.call returns the jqXHR like Frappe's. Run like help_widget.test.mjs (see there).
import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { afterEach, describe, it } from "node:test";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { JSDOM } = require("jsdom");
const make_jquery = require("jquery");

const SOURCE = fs.readFileSync(
  path.resolve(
    path.dirname(fileURLToPath(import.meta.url)),
    "../../kordalo_help/page/help/help.js"
  ),
  "utf8"
);

const tick = () => new Promise((resolve) => setTimeout(resolve, 5));
async function until(condition, ms = 3000) {
  const end = Date.now() + ms;
  while (!condition()) {
    if (Date.now() > end) return false;
    await tick();
  }
  return true;
}
const plain = (value) => JSON.parse(JSON.stringify(value));

// ask_delay holds back the answer (ms), so a test can send the answer so far meanwhile (emit).
function boot({
  sees_questions = true,
  ask_reply = null,
  ask_delay = 0,
  suggestions = [],
} = {}) {
  const dom = new JSDOM("<!doctype html><html><body></body></html>", {
    url: "http://localhost/app/help",
    runScripts: "outside-only",
  });
  const { window } = dom;
  const $ = make_jquery(window);
  window.$ = window.jQuery = $;
  window.__ = (text, args) =>
    args ? text.replace(/\{(\d+)\}/g, (_, i) => args[i]) : text;
  const calls = [];
  const listeners = {};
  const replies = {
    status: {
      enabled: true,
      daily_limit: 50,
      remaining: 9,
      sees_questions,
      suggestions,
    },
    list_guides: [],
    search: [],
    ask: ask_reply || {
      answer: "Do this.",
      answer_html: "<p>Do this.</p>",
      sources: [],
      error: null,
      enabled: true,
      remaining: 8,
      question_id: "q-9",
    },
    feedback: { ok: true },
  };
  $.ajaxTransport("+*", (options) => ({
    send(_headers, complete) {
      const method = options.url.split("?")[0].split(".").pop();
      setTimeout(
        () =>
          complete(200, "success", {
            text: JSON.stringify({ message: replies[method] }),
          }),
        method === "ask" ? ask_delay : 0
      );
    },
    abort() {},
  }));
  window.frappe = {
    pages: { help: {} },
    ui: {
      make_app_page({ parent }) {
        parent.page = {
          main: $("<div>").appendTo(window.document.body),
          set_title() {},
        };
      },
      form: {
        make_control({ parent }) {
          const $input = $("<textarea>").appendTo(parent);
          return {
            $input,
            parent: $(parent),
            get_input_value: () => $input.val(),
            set_input: (value) => $input.val(value),
          };
        },
      },
    },
    utils: {
      escape_html: (text) =>
        String(text)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;"),
      debounce: (fn) => fn,
    },
    router: { on() {} },
    // Frappe's realtime client (Socket.IO); emit() below plays a server event.
    realtime: {
      on(event, fn) {
        (listeners[event] = listeners[event] || []).push(fn);
      },
    },
    get_route: () => ["help"],
    set_route() {},
    route_options: null,
    call(opts) {
      calls.push(opts);
      return $.ajax({
        url: `/api/method/${opts.method}`,
        type: opts.type || "POST",
        data: opts.args,
        dataType: "json",
      });
    },
  };
  window.eval(SOURCE);
  const wrapper = window.document.createElement("div");
  window.frappe.pages.help.on_page_load(wrapper);
  const help = wrapper.kordalo_help;
  const fed = () =>
    calls.filter((c) => c.method.endsWith(".feedback")).map((c) => c.args);
  const row = () => window.document.querySelector(".kh-chat-log .kh-feedback");
  async function ask(question) {
    help.question_control.set_input(question);
    help.ask();
    await until(() => !help.busy);
    await tick();
  }
  const emit = (event, data) =>
    (listeners[event] || []).forEach((fn) => fn(data));
  const asked = () =>
    calls.filter((c) => c.method.endsWith(".ask")).map((c) => c.args);
  return { window, help, fed, row, ask, emit, asked };
}

describe("Help page assistant", () => {
  let t;
  afterEach(() => t && t.window.close());

  it("offers questions to start with, and asks the one that is clicked", async () => {
    t = boot({ suggestions: ["Who owes me <b>most</b>?", "How do I sell?"] });
    await until(() => t.help.status.remaining === 9);
    const buttons = () => [
      ...t.window.document.querySelectorAll(".kh-chat-log .kh-suggestion"),
    ];
    assert.deepEqual(
      buttons().map((b) => b.textContent),
      ["Who owes me <b>most</b>?", "How do I sell?"]
    );
    buttons()[1].click();
    assert.deepEqual(
      t.asked().map((a) => a.question),
      ["How do I sell?"]
    );
    assert.equal(buttons().length, 0); // only in an empty chat
    await until(() => !t.help.busy);
  });

  it("shows the answer while it is written, as plain text, then the full answer", async () => {
    t = boot({ ask_delay: 150 });
    await until(() => t.help.status.remaining === 9);
    t.help.question_control.set_input("how much does Ali owe?");
    t.help.ask();
    const [{ stream_id }] = t.asked();
    assert.match(stream_id, /^[A-Za-z0-9_-]{8,64}$/);
    const bubble = () =>
      t.window.document.querySelector(".kh-chat-log .kh-pending");
    t.emit("kordalo_help_answer", {
      id: stream_id,
      text: "",
      looking_up: "guides",
    });
    assert.equal(bubble().textContent, "Reading the guides…");
    t.emit("kordalo_help_answer", {
      id: stream_id,
      text: "",
      looking_up: "data",
    });
    assert.equal(bubble().textContent, "Checking your data…");
    const sneaky = "Ali owes <img src=x onerror=alert(1)> Rs";
    t.emit("kordalo_help_answer", { id: stream_id, text: sneaky });
    assert.equal(bubble().textContent, sneaky);
    assert.equal(t.window.document.querySelector(".kh-chat-log img"), null);
    t.emit("kordalo_help_answer", { id: "another-tab-1234", text: "Not this" });
    assert.equal(bubble().textContent, sneaky);
    await until(() => !t.help.busy);
    await tick();
    assert.equal(bubble(), null);
    const log = () =>
      t.window.document.querySelector(".kh-chat-log").textContent;
    assert.ok(log().includes("Do this."), log());
    t.emit("kordalo_help_answer", { id: stream_id, text: "late" });
    assert.ok(!log().includes("late"), log());
  });

  it("shows the owner the questions people asked", async () => {
    t = boot();
    await until(() => t.help.status.remaining === 9);
    const link = t.window.document.querySelector(".kh-questions-link");
    assert.equal(link.hidden, false);
    assert.equal(link.getAttribute("href"), "/app/help-question");
  });

  it("hides that link from everyone else", async () => {
    t = boot({ sees_questions: false });
    await until(() => t.help.status.remaining === 9);
    assert.equal(
      t.window.document.querySelector(".kh-questions-link").hidden,
      true
    );
  });

  it("asks whether the answer helped: 👍, or 👎 with a note", async () => {
    t = boot();
    await until(() => t.help.status.remaining === 9);
    await t.ask("how do I sell on credit?");
    t.row().querySelector(".kh-feedback-down").click();
    t.row().querySelector(".kh-feedback-note").value = "wrong screen";
    t.row().querySelector(".kh-feedback-send").click();
    await until(() => t.fed().length);
    assert.deepEqual(plain(t.fed()), [
      { question_id: "q-9", helpful: 0, note: "wrong screen" },
    ]);
    assert.ok(t.row().textContent.includes("Thanks"));

    await t.ask("and a refund?");
    const rows = t.window.document.querySelectorAll(
      ".kh-chat-log .kh-feedback"
    );
    rows[rows.length - 1].querySelector(".kh-feedback-up").click();
    await until(() => t.fed().length === 2);
    assert.deepEqual(plain(t.fed()[1]), {
      question_id: "q-9",
      helpful: 1,
      note: "",
    });
  });

  it("keeps a typed note when the chat is redrawn", async () => {
    t = boot();
    await until(() => t.help.status.remaining === 9);
    await t.ask("how do I sell on credit?");
    t.row().querySelector(".kh-feedback-down").click();
    const note = t.row().querySelector(".kh-feedback-note");
    note.value = "wrong screen";
    note.dispatchEvent(new t.window.Event("input", { bubbles: true }));
    t.help.render_chat();
    assert.equal(
      t.row().querySelector(".kh-feedback-note").value,
      "wrong screen"
    );
  });

  it("shows no buttons for an answer without a question id", async () => {
    t = boot({
      ask_reply: {
        answer: "Hi",
        answer_html: "<p>Hi</p>",
        sources: [],
        error: null,
        enabled: true,
        remaining: 7,
      },
    });
    await until(() => t.help.status.remaining === 9);
    await t.ask("hi");
    assert.equal(t.row(), null);
  });
});
