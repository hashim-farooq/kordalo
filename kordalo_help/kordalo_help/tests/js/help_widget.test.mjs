// Tests for the Help tab (public/js/help_widget.js), run in jsdom with Frappe's own jQuery (3.7.1).
// frappe.call is stubbed to return a jQuery promise, exactly like Frappe's, so a chain that only a
// real Promise supports (such as .finally) fails here the way it fails in the browser.
//
// CI installs jsdom and jquery into a temporary folder (the repo's package.json is regenerated from
// upstream) and points NODE_PATH at it:
//   npm install --prefix /tmp/help-js jsdom@24.1.3 jquery@3.7.1
//   NODE_PATH=/tmp/help-js/node_modules node --test "kordalo_help/kordalo_help/tests/js/*.test.mjs"
// (a glob, not the folder: Node 24 loads a folder argument as a module).
import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { afterEach, beforeEach, describe, it } from "node:test";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { JSDOM } = require("jsdom");
const make_jquery = require("jquery");

const SOURCE = fs.readFileSync(
  path.resolve(
    path.dirname(fileURLToPath(import.meta.url)),
    "../../public/js/help_widget.js"
  ),
  "utf8"
);

const tick = () => new Promise((resolve) => setTimeout(resolve, 5));
// Values built inside the jsdom window carry that realm's prototypes; compare plain copies.
const plain = (value) => JSON.parse(JSON.stringify(value));
// Waits for a condition instead of a fixed time, so a slow (cold) run behaves like a fast one.
async function until(condition, ms = 3000) {
  const end = Date.now() + ms;
  while (!condition()) {
    if (Date.now() > end) return false;
    await tick();
  }
  return true;
}

// Help's requests go through a real $.ajax, answered in-process by a jQuery transport, and
// frappe.call is copied from Frappe's (frappe/public/js/frappe/request.js): it attaches its handlers
// after $.ajax returns, shows the server's messages in .always and status-code messages in .fail.
// So the order of events when a request settles is the browser's.
//
// ask_reply replaces the server's answer (e.g. { error: "unavailable" }). ask_fails ("red" or
// "quiet") makes the ask request fail; status_fails makes that many status requests fail (kind:
// status_failure), then lets them succeed. "red" fails like a server exception (a red message from
// the server), "quiet" like a 502 (Frappe shows a plain, blue message). delays holds per-method
// response delays in ms. user is who is logged in; stored is what the tab's sessionStorage already
// holds for the chat (as a string), e.g. from before a logout.
const FAILURES = {
  red: [
    417,
    {
      exc_type: "ValidationError",
      _server_messages: JSON.stringify([
        JSON.stringify({ message: "Help request failed", indicator: "red" }),
      ]),
    },
  ],
  quiet: [502, {}],
};

function boot({
  answer = "Do this.",
  enabled = true,
  ask_reply = null,
  ask_fails = false,
  status_fails = 0,
  status_failure = "red",
  feedback_fails = false,
  route = ["Form", "Sales Invoice", "ACC-SINV-0001"],
  url = "http://localhost/app/sales-invoice/ACC-SINV-0001",
  path_on_screen = null,
  delays = {},
  user = "cashier@example.com",
  stored = null,
  suggestions = undefined,
} = {}) {
  const dom = new JSDOM("<!doctype html><html><body></body></html>", {
    url,
    runScripts: "outside-only",
  });
  const { window } = dom;
  const $ = make_jquery(window);
  window.$ = window.jQuery = $;
  window.__ = (text, args) =>
    args ? text.replace(/\{(\d+)\}/g, (_, i) => args[i]) : text;
  const calls = [];
  const shown = [];
  const listeners = {};

  function respond(method) {
    if (method === "ask" && ask_fails)
      return FAILURES[ask_fails === true ? "red" : ask_fails];
    if (method === "status" && status_fails > 0) {
      status_fails -= 1;
      return FAILURES[status_failure];
    }
    if (method === "feedback" && feedback_fails) return FAILURES.red;
    const replies = {
      status: { enabled, daily_limit: 50, remaining: 49, suggestions },
      ask: ask_reply || {
        answer,
        answer_html: `<p>${answer}</p>`,
        sources: [],
        error: null,
        enabled,
        remaining: 48,
        question_id: "q-1",
      },
      search: [],
      feedback: { ok: true },
    };
    return [200, { message: replies[method] }];
  }
  $.ajaxTransport("+*", (options) => ({
    send(_headers, complete) {
      const method = options.url.split("?")[0].split(".").pop();
      setTimeout(() => {
        const [status, body] = respond(method);
        complete(status, status === 200 ? "success" : "error", {
          text: JSON.stringify(body),
        });
      }, delays[method] || 0);
    },
    abort() {},
  }));

  if (stored != null)
    window.sessionStorage.setItem("kordalo-help-chat", stored);
  window.frappe = {
    session: { user },
    utils: {
      escape_html: (text) =>
        String(text)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;"),
    },
    get_route: () => route,
    // Frappe's realtime client (Socket.IO); emit() below plays a server event.
    realtime: {
      on(event, fn) {
        (listeners[event] = listeners[event] || []).push(fn);
      },
    },
    // Frappe's router; path_on_screen is the address without the app or workspace part.
    router: path_on_screen
      ? { on() {}, path_on_screen: () => path_on_screen }
      : { on() {} },
    // Like Frappe's: returns the jqXHR (a jQuery promise with then/catch but no finally).
    call(opts) {
      calls.push(opts);
      return $.ajax({
        url: `/api/method/${opts.method}`,
        type: opts.type || "POST",
        data: opts.args,
        dataType: "json",
      })
        .done(() => {})
        .always((data) => {
          // frappe.request.cleanup: show the server's messages.
          let r = data;
          if (data && typeof data.responseText === "string") {
            try {
              r = JSON.parse(data.responseText);
            } catch (e) {
              r = null;
            }
          }
          if (r && r._server_messages) {
            window.frappe.msgprint(JSON.parse(r._server_messages));
          }
        })
        .fail((xhr) => {
          // Frappe's status-code handlers.
          if (xhr.status === 502)
            window.frappe.msgprint("Internal Server Error");
        });
    },
    // Kordalo's own message functions: they must still run after Help starts watching them. Like
    // Frappe's, msgprint shows a list of messages one by one.
    msgprint(msg) {
      if (Array.isArray(msg)) {
        msg.forEach((m) => window.frappe.msgprint(m));
        return;
      }
      shown.push(msg);
    },
    show_alert(msg) {
      shown.push(msg);
    },
  };
  window.frappe.toast = window.frappe.show_alert;
  window.msgprint = window.frappe.msgprint;
  window.cur_frm = {
    doctype: "Sales Invoice",
    is_new: () => false,
    doc: { docstatus: 0 },
    meta: { is_submittable: 1 },
  };
  // Frappe's request bookkeeping (request.js): counts requests on ajaxSend and, on ajaxComplete of
  // the last one, runs the callbacks queued with frappe.after_ajax. Registered before Help loads,
  // like Frappe's.
  window.frappe.request = { ajax_count: 0, waiting_for_ajax: [] };
  $(window.document).ajaxSend(() => (window.frappe.request.ajax_count += 1));
  $(window.document).ajaxComplete(() => {
    window.frappe.request.ajax_count -= 1;
    if (!window.frappe.request.ajax_count) {
      window.frappe.request.waiting_for_ajax.splice(0).forEach((fn) => fn());
    }
  });
  window.frappe.after_ajax = (fn) =>
    new Promise((resolve) => {
      if (window.frappe.request.ajax_count) {
        window.frappe.request.waiting_for_ajax.push(() => resolve(fn && fn()));
      } else {
        resolve(fn && fn());
      }
    });
  window.eval(SOURCE);
  $(window.document).trigger("app_ready");
  const widget = window.kordalo_help_widget;
  const panel = () => window.document.querySelector(".kh-panel");
  const asked = () =>
    calls.filter((c) => c.method.endsWith(".ask")).map((c) => c.args);
  const searched = () =>
    calls.filter((c) => c.method.endsWith(".search")).map((c) => c.args);
  const dot = () =>
    window.document.querySelector(".kh-tab").classList.contains("kh-tab-alert");
  const fed = () =>
    calls.filter((c) => c.method.endsWith(".feedback")).map((c) => c.args);
  const feedback_row = () =>
    window.document.querySelector(".kh-panel-log .kh-feedback");
  async function ask(question) {
    widget.$input.val(question);
    widget.ask();
    await until(() => !widget.busy);
    await tick();
  }
  const emit = (event, data) =>
    (listeners[event] || []).forEach((fn) => fn(data));
  return {
    emit,
    window,
    $,
    widget,
    panel,
    asked,
    searched,
    dot,
    ask,
    shown,
    fed,
    feedback_row,
  };
}

describe("Help tab", () => {
  let t;
  beforeEach(async () => {
    t = boot();
    t.widget.toggle(true);
    await until(() => t.widget.status); // the panel asks once whether the assistant is on
  });
  // Closing the window clears its timers (the widget keeps a 10-minute one for the red dot).
  afterEach(() => t.window.close());

  it("shows the answer and stops 'Thinking…' (frappe.call returns a jQuery promise)", async () => {
    await t.ask("how do I sell on credit?");
    const log = t.panel().querySelector(".kh-panel-log").textContent;
    assert.ok(log.includes("Do this."), log);
    assert.ok(!log.includes("Thinking"), log);
    assert.equal(t.widget.busy, false);
    await t.ask("and then?");
    assert.equal(t.asked().length, 2, "a second question is sent too");
  });

  it("shows a kept chat only to the person who had it, not the next one to log in on the tab", async () => {
    await t.ask("how much does Ali owe?");
    const kept = t.window.sessionStorage.getItem("kordalo-help-chat");
    assert.ok(kept.includes("Do this."), kept);
    const same = boot({ stored: kept });
    const next = boot({ stored: kept, user: "owner@example.com" });
    // A chat kept the old way (a bare list, with no owner) is dropped too.
    const old = boot({
      stored: JSON.stringify([{ role: "user", content: "hi" }]),
    });
    try {
      assert.equal(same.widget.messages.length, 2);
      assert.deepEqual(plain(next.widget.messages), []);
      assert.equal(
        next.window.sessionStorage.getItem("kordalo-help-chat"),
        null
      );
      assert.deepEqual(plain(old.widget.messages), []);
    } finally {
      [same, next, old].forEach((other) => other.window.close());
    }
  });

  it("offers questions to start with, and asks the one that is clicked", async () => {
    t.window.close();
    t = boot({ suggestions: ["Who owes me <b>most</b>?", "How do I sell?"] });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await tick();
    const buttons = () => [...t.panel().querySelectorAll(".kh-suggestion")];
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
    await until(() => !t.widget.busy);
  });

  it("shows the answer while it is written, as plain text, then the full answer", async () => {
    t.window.close();
    t = boot({ delays: { ask: 150 } });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    t.widget.$input.val("how much does Ali owe?");
    t.widget.ask();
    const [{ stream_id }] = t.asked();
    assert.match(stream_id, /^[A-Za-z0-9_-]{8,64}$/);
    const bubble = () => t.panel().querySelector(".kh-pending");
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
    assert.equal(t.panel().querySelector(".kh-panel-log img"), null);
    t.emit("kordalo_help_answer", { id: "another-tab-1234", text: "Not this" });
    assert.equal(bubble().textContent, sneaky);
    await until(() => !t.widget.busy);
    await tick();
    assert.equal(bubble(), null);
    const log = () => t.panel().querySelector(".kh-panel-log").textContent;
    assert.ok(log().includes("Do this."), log());
    t.emit("kordalo_help_answer", { id: stream_id, text: "late" });
    assert.ok(!log().includes("late"), log());
    // Only finished questions are kept for the tab.
    const kept = JSON.parse(
      t.window.sessionStorage.getItem("kordalo-help-chat")
    );
    assert.deepEqual(
      kept.messages.map((m) => m.role),
      ["user", "assistant"]
    );
  });

  it("never puts a record's name in the screen it sends", async () => {
    // [route, address, address without the app/workspace part, expected screen]
    const cases = [
      [
        ["print", "Customer", "Talha Butt"],
        "/desk/print/Customer/Talha%20Butt",
        null,
        "print Customer",
      ],
      // a link to a record the person can't read: the router leaves the raw route...
      [
        ["customer", "Talha Butt"],
        "/desk/customer/Talha%20Butt",
        null,
        "customer",
      ],
      // ...and keeps the workspace part in front of it, since what follows can't be opened
      [
        ["selling", "customer", "Talha Butt"],
        "/desk/selling/customer/Talha%20Butt",
        null,
        "selling",
      ],
      // a page, under the workspace Frappe writes in front of it
      [["sales-funnel"], "/desk/crm/sales-funnel", null, "sales funnel"],
      // a stray "%" doesn't break the Help tab
      [["print", "Item", "10%"], "/desk/print/Item/10%", null, "print Item"],
      // before the router has resolved: the address, without the workspace part
      [
        [],
        "/desk/selling/customer/Talha%20Butt",
        "/desk/customer/Talha%20Butt",
        "customer",
      ],
      [
        [],
        "/desk/accounts/sales-invoice/new",
        "/desk/sales-invoice/new",
        "sales invoice form (new)",
      ],
      [[], "/desk/sales-invoice/view/report", null, "sales invoice report"],
      [[], "/desk/item/10%", null, "item"],
      [[], "/desk", null, "apps screen"],
    ];
    for (const [route, path, on_screen, expected] of cases) {
      const t2 = boot({
        route,
        url: `http://localhost${path}`,
        path_on_screen: on_screen,
      });
      assert.ok(t2.widget, `the Help tab loads on ${path}`);
      t2.widget.toggle(true);
      await until(() => t2.widget.status);
      await t2.ask("why can't I open this?");
      assert.equal(t2.asked()[0].screen, expected, path);
      t2.window.close();
    }
  });

  it("tells the assistant the screen and the document's status", async () => {
    await t.ask("what next?");
    assert.equal(
      t.asked()[0].screen,
      "Sales Invoice form (draft, not submitted)"
    );
  });

  it("offers the last red message once, as plain text, with the next question", async () => {
    t.window.frappe.msgprint(
      JSON.stringify({
        message: "<b>Not enough</b> stock of <i>Kaju</i>",
        title: "Error",
        indicator: "red",
      })
    );
    const box = t.panel().querySelector(".kh-panel-error");
    assert.equal(box.hidden, false);
    assert.ok(
      box.textContent.includes("Error: Not enough stock of Kaju"),
      box.textContent
    );
    assert.ok(
      t.window.document
        .querySelector(".kh-tab")
        .classList.contains("kh-tab-alert")
    );

    await t.ask("why?");
    assert.equal(t.asked()[0].screen_error, "Error: Not enough stock of Kaju");
    assert.equal(box.hidden, true, "sent once, then gone");
    assert.ok(
      t
        .panel()
        .querySelector(".kh-bubble-note")
        .textContent.includes("Not enough stock")
    );

    await t.ask("and now?");
    assert.equal(t.asked()[1].screen_error, "");
  });

  it("'Explain this error' asks about the message", async () => {
    t.window.frappe.show_alert({
      message: "Price is not set for the item.",
      indicator: "orange",
    });
    t.panel().querySelector(".kh-panel-error-explain").click();
    await until(() => t.asked().length && !t.widget.busy);
    const [args] = t.asked();
    assert.equal(args.screen_error, "Price is not set for the item.");
    assert.equal(
      args.question,
      "What does this message mean, and how do I fix it?"
    );
  });

  it("ignores ordinary (blue or green) messages", async () => {
    t.window.frappe.msgprint("Saved");
    t.window.frappe.msgprint({ message: "Submitted", indicator: "green" });
    t.window.frappe.show_alert("Copied");
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
    await t.ask("hi");
    assert.equal(t.asked()[0].screen_error, "");
  });

  it("× leaves the message out", async () => {
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    t.panel().querySelector(".kh-panel-error-remove").click();
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
    await t.ask("why?");
    assert.equal(t.asked()[0].screen_error, "");
  });

  it("does not offer a message older than 10 minutes", async () => {
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    const now = Date.now;
    t.window.Date.now = () => now() + 11 * 60 * 1000;
    try {
      t.widget.render();
      assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
      await t.ask("why?");
      assert.equal(t.asked()[0].screen_error, "");
    } finally {
      t.window.Date.now = now;
    }
  });

  it("never runs the message's HTML and shows it escaped", async () => {
    t.window.frappe.msgprint({
      message:
        '<script>window.pwned = 1</script>Bad &lt;b&gt;rate&lt;/b&gt;<img src=x onerror="window.pwned = 2">',
      indicator: "red",
    });
    await tick();
    assert.equal(t.window.pwned, undefined);
    const text = t.panel().querySelector(".kh-panel-error-text");
    assert.equal(text.querySelector("b"), null);
    assert.ok(text.textContent.includes("Bad <b>rate</b>"), text.textContent);
  });

  it("still shows Kordalo's own messages, whichever way they are called", () => {
    const red = { message: "Missing Fields", indicator: "red" };
    t.window.frappe.msgprint(red);
    t.window.msgprint("Saved");
    t.window.frappe.show_alert({ message: "Copied", indicator: "green" });
    t.window.frappe.toast("Done");
    assert.deepEqual(
      t.shown.map((m) => (typeof m === "string" ? m : m.message)),
      ["Missing Fields", "Saved", "Copied", "Done"]
    );
  });

  it("keeps Frappe's list items and line breaks apart", async () => {
    // Exactly how Frappe builds "Missing Fields" (frappe/public/js/frappe/form/save.js).
    t.window.frappe.msgprint({
      title: "Missing Fields",
      indicator: "red",
      message:
        "Please fill the following mandatory fields before saving:<br><br><ul><li>Customer</li><li>Posting Date</li></ul>",
    });
    await t.ask("why?");
    assert.equal(
      t.asked()[0].screen_error,
      "Missing Fields: Please fill the following mandatory fields before saving: • Customer • Posting Date"
    );
    t.window.frappe.msgprint({
      message: "Row #1: Not enough stock<br>Item Kaju<br>Warehouse Stores",
      indicator: "red",
    });
    await t.ask("and this?");
    assert.equal(
      t.asked()[1].screen_error,
      "Row #1: Not enough stock Item Kaju Warehouse Stores"
    );
  });

  it("keeps a real error that appears while a question is being answered", async () => {
    t.widget.$input.val("how do I save?");
    t.widget.ask();
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    await until(() => !t.widget.busy);
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, false);
    await t.ask("why?");
    assert.equal(t.asked()[1].screen_error, "Missing Fields: Customer");
  });
});

describe("Help tab, did this help?", () => {
  let t;
  afterEach(() => t && t.window.close());

  it("asks whether the answer helped, and 👍 sends it", async () => {
    t = boot();
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("how do I sell on credit?");
    assert.ok(t.feedback_row().textContent.includes("Did this help?"));
    t.feedback_row().querySelector(".kh-feedback-up").click();
    await until(() => t.fed().length);
    assert.deepEqual(plain(t.fed()), [
      { question_id: "q-1", helpful: 1, note: "" },
    ]);
    assert.ok(t.feedback_row().textContent.includes("Thanks"));
    assert.equal(t.feedback_row().querySelector("button"), null);
  });

  it("👎 asks what they were trying to do, and sends the note", async () => {
    t = boot();
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("how do I sell on credit?");
    t.feedback_row().querySelector(".kh-feedback-down").click();
    const note = t.feedback_row().querySelector(".kh-feedback-note");
    assert.ok(note, "a note box appears");
    note.value = "  send the bill on WhatsApp ";
    t.feedback_row().querySelector(".kh-feedback-send").click();
    await until(() => t.fed().length);
    assert.deepEqual(plain(t.fed()), [
      { question_id: "q-1", helpful: 0, note: "send the bill on WhatsApp" },
    ]);
    assert.ok(t.feedback_row().textContent.includes("Thanks"));
  });

  it("Enter in the note sends it", async () => {
    t = boot();
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("how do I sell on credit?");
    t.feedback_row().querySelector(".kh-feedback-down").click();
    const note = t.feedback_row().querySelector(".kh-feedback-note");
    note.value = "wrong steps";
    note.dispatchEvent(
      new t.window.KeyboardEvent("keydown", { key: "Enter", bubbles: true })
    );
    await until(() => t.fed().length);
    assert.equal(t.fed()[0].note, "wrong steps");
    assert.equal(
      t.asked().length,
      1,
      "Enter in the note doesn't ask a question"
    );
  });

  it("keeps a typed note when the chat is redrawn", async () => {
    t = boot();
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("how do I sell on credit?");
    t.feedback_row().querySelector(".kh-feedback-down").click();
    const note = t.feedback_row().querySelector(".kh-feedback-note");
    note.value = "I wanted the POS";
    note.dispatchEvent(new t.window.Event("input", { bubbles: true }));
    t.widget.render(); // e.g. another question was asked meanwhile
    assert.equal(
      t.feedback_row().querySelector(".kh-feedback-note").value,
      "I wanted the POS"
    );
    t.feedback_row().querySelector(".kh-feedback-send").click();
    await until(() => t.fed().length);
    assert.equal(t.fed()[0].note, "I wanted the POS");
  });

  it("offers the buttons again if sending fails", async () => {
    t = boot({ feedback_fails: true });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("how do I sell on credit?");
    t.feedback_row().querySelector(".kh-feedback-up").click();
    await until(() => t.fed().length);
    await until(() => t.feedback_row().querySelector(".kh-feedback-up"));
    assert.ok(t.feedback_row().querySelector(".kh-feedback-up"));
    assert.equal(
      t.panel().querySelector(".kh-panel-error").hidden,
      true,
      "Help's own failure isn't offered"
    );
  });

  it("shows no buttons for answers that weren't kept (no question id)", async () => {
    t = boot({
      ask_reply: {
        answer: "Hi",
        answer_html: "<p>Hi</p>",
        sources: [],
        error: null,
        enabled: true,
        remaining: 4,
      },
    });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("hi");
    assert.equal(t.feedback_row(), null);
  });
});

describe("Help tab, other server replies", () => {
  let t;
  afterEach(() => t && t.window.close());

  it("shows the red dot without the panel ever being opened", async () => {
    t = boot();
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    assert.equal(await until(() => t.dot()), true);
  });

  it("offers nothing where the assistant is off", async () => {
    t = boot({ enabled: false });
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    // Before the server has said whether the assistant is on, nothing is offered...
    assert.equal(t.dot(), false);
    t.widget.toggle(true);
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
    assert.equal(t.dot(), false);
    // ...and once it says "off", still nothing.
    await until(() => t.widget.status);
    await tick();
    assert.equal(t.dot(), false);
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
  });

  it("when no provider can answer, searches the guides for the error, not the canned question", async () => {
    t = boot({
      ask_reply: {
        error: "unavailable",
        message: "Not available",
        answer: "",
        sources: [],
      },
    });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    t.window.frappe.msgprint({
      message: "Price is not set for the item",
      indicator: "orange",
    });
    t.panel().querySelector(".kh-panel-error-explain").click();
    await until(() => t.searched().length);
    assert.deepEqual(
      t.searched().map((a) => a.query),
      ["Price is not set for the item"]
    );
  });

  it("when no provider can answer, searches with a typed question and the message together", async () => {
    t = boot({
      ask_reply: {
        error: "unavailable",
        message: "Not available",
        answer: "",
        sources: [],
      },
    });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    t.window.frappe.msgprint({
      message: "Price is not set for the item",
      indicator: "orange",
    });
    await t.ask("how do I record a sale on credit?");
    await until(() => t.searched().length);
    assert.deepEqual(
      t.searched().map((a) => a.query),
      ["how do I record a sale on credit? Price is not set for the item"]
    );
  });

  it("a failed status request doesn't replace the person's real error", async () => {
    t = boot({ status_fails: 1 });
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    await until(() => t.window.kordalo_help_widget.status_request == null);
    await tick();
    t.widget.toggle(true); // the second status request succeeds
    await until(() => t.widget.status);
    await tick();
    const text = t
      .panel()
      .querySelector(".kh-panel-error-text")
      .getAttribute("title");
    assert.equal(text, "Missing Fields: Customer");
  });

  it("'Explain this error' on a message that has just expired sends nothing and hides the box", async () => {
    t = boot();
    t.widget.toggle(true);
    await until(() => t.widget.status);
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, false);
    const now = Date.now;
    t.window.Date.now = () => now() + 10 * 60 * 1000 + 500; // before the box's own timer hides it
    try {
      t.panel().querySelector(".kh-panel-error-explain").click();
      await tick();
      assert.equal(t.asked().length, 0);
      assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
    } finally {
      t.window.Date.now = now;
    }
  });

  it("keeps a real error that appears while a status request fails without a message", async () => {
    t = boot({
      status_fails: 1,
      status_failure: "quiet",
      delays: { status: 40 },
    });
    t.widget.toggle(true); // starts the status request, which will fail like a 502
    t.window.frappe.msgprint({
      message: "Missing Fields: Customer",
      indicator: "red",
    });
    await until(() => t.widget.status_request == null);
    await tick();
    t.widget.toggle(false);
    t.widget.toggle(true); // the second status request succeeds
    await until(() => t.widget.status);
    await tick();
    const text = t
      .panel()
      .querySelector(".kh-panel-error-text")
      .getAttribute("title");
    assert.equal(text, "Missing Fields: Customer");
  });

  it("offers none of Help's own failures, even while it doesn't know whether the assistant is on", async () => {
    t = boot({ ask_fails: "red", status_fails: 2, status_failure: "red" });
    t.widget.toggle(true); // status request 1 fails with a red message
    await until(() => t.widget.status_request == null);
    await t.ask("how do I save?"); // the ask fails with a red message
    t.widget.toggle(false);
    t.widget.toggle(true); // status request 2 fails with a red message
    await until(() => t.widget.status_request == null);
    await tick();
    t.widget.toggle(false);
    t.widget.toggle(true); // status request 3 succeeds
    await until(() => t.widget.status);
    await tick();
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
    assert.equal(t.dot(), false);
  });

  it("keeps a real error from a frappe.after_ajax callback that runs as a Help request finishes", async () => {
    t = boot({ delays: { ask: 30 } });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    t.widget.$input.val("how do I add tax?");
    t.widget.ask();
    // e.g. a new invoice recalculating its totals once the requests in flight are done
    t.window.frappe.after_ajax(() =>
      t.window.frappe.msgprint({
        message: "Exchange Rate is mandatory",
        indicator: "red",
      })
    );
    await until(() => !t.widget.busy);
    await tick();
    assert.equal(t.shown.at(-1).message, "Exchange Rate is mandatory"); // the person saw it
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, false);
    assert.equal(t.dot(), true);
  });

  it("does not offer the Help request's own failure as the person's error", async () => {
    t = boot({ ask_fails: true });
    t.widget.toggle(true);
    await until(() => t.widget.status);
    await t.ask("how do I save?");
    assert.equal(t.panel().querySelector(".kh-panel-error").hidden, true);
    assert.equal(t.dot(), false);
    const log = t.panel().querySelector(".kh-panel-log").textContent;
    assert.ok(log.includes("Something went wrong"), log);
  });
});
