// Tests for the Help tab (public/js/help_widget.js), run in jsdom with Frappe's own jQuery (3.7.1).
// frappe.call is stubbed to return a jQuery promise, exactly like Frappe's, so a chain that only a
// real Promise supports (such as .finally) fails here the way it fails in the browser.
//
// CI installs jsdom and jquery into a temporary folder (the repo's package.json is regenerated from
// upstream) and points NODE_PATH at it:
//   npm install --prefix /tmp/help-js jsdom@24.1.3 jquery@3.7.1
//   NODE_PATH=/tmp/help-js/node_modules node --test kordalo_help/kordalo_help/tests/js/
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

function boot({ answer = "Do this.", enabled = true } = {}) {
  const dom = new JSDOM("<!doctype html><html><body></body></html>", {
    url: "http://localhost/app/sales-invoice/ACC-SINV-0001",
    runScripts: "outside-only",
  });
  const { window } = dom;
  const $ = make_jquery(window);
  window.$ = window.jQuery = $;
  window.__ = (text, args) =>
    args ? text.replace(/\{(\d+)\}/g, (_, i) => args[i]) : text;
  const calls = [];
  const shown = [];
  window.frappe = {
    session: { user: "cashier@example.com" },
    utils: {
      escape_html: (text) =>
        String(text)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;"),
    },
    get_route: () => ["Form", "Sales Invoice", "ACC-SINV-0001"],
    router: { on() {} },
    // Frappe's frappe.call returns a jqXHR: a jQuery promise with then/catch but no finally.
    call(opts) {
      calls.push(opts);
      const method = opts.method.split(".").pop();
      const replies = {
        status: { enabled, daily_limit: 50, remaining: 49 },
        ask: {
          answer,
          answer_html: `<p>${answer}</p>`,
          sources: [],
          error: null,
          enabled,
          remaining: 48,
        },
        search: [],
      };
      const deferred = $.Deferred();
      setTimeout(() => deferred.resolve({ message: replies[method] }), 0);
      return deferred.promise();
    },
    // Kordalo's own message functions: they must still run after Help starts watching them.
    msgprint(msg) {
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
  window.eval(SOURCE);
  $(window.document).trigger("app_ready");
  const widget = window.kordalo_help_widget;
  const panel = () => window.document.querySelector(".kh-panel");
  const asked = () =>
    calls.filter((c) => c.method.endsWith(".ask")).map((c) => c.args);
  async function ask(question) {
    widget.$input.val(question);
    widget.ask();
    await tick();
    await tick();
  }
  return { window, $, widget, panel, asked, ask, shown };
}

describe("Help tab", () => {
  let t;
  beforeEach(() => {
    t = boot();
    t.widget.toggle(true);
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
    await tick();
    await tick();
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
});
