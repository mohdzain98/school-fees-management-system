/**
 * Save payments on the student page without a page reload.
 *
 * Intercepts the payment form, checks the amount against the balance, POSTs
 * JSON to /api/students/<id>/payments, then adds the new row to the history
 * and updates the paid/balance figures in place. Without JS the form posts
 * normally and the server redirects back.
 */
(() => {
  "use strict";

  const form = document.getElementById("payment-form");
  if (!form) return;

  const amount = document.getElementById("amount");
  const method = document.getElementById("method");
  const note = document.getElementById("note");
  const button = form.querySelector("button");
  const status = document.getElementById("payment-status");
  const rows = document.getElementById("payment-rows");
  const inr = (n) => "₹" + Number(n).toLocaleString("en-IN");
  let balance = Number(form.dataset.balance);

  function amountError() {
    const value = Number(amount.value);
    if (amount.value.trim() === "" || !Number.isInteger(value) || value <= 0) {
      return "Enter a whole amount above zero.";
    }
    if (value > balance) return `Only ${inr(balance)} is left to pay.`;
    return "";
  }

  function showError(message) {
    amount.setCustomValidity(message);
    amount.classList.toggle("is-invalid", Boolean(message));
    form.querySelector(".invalid-feedback").textContent = message;
  }

  function setStatus(message, ok) {
    status.textContent = message;
    status.className = `small mt-2 ${ok ? "text-collected" : "text-danger"}`;
  }

  function addHistoryRow(p) {
    rows.querySelector("tr.empty")?.remove();
    const tr = document.createElement("tr");
    const date = new Date(p.paid_on + "T00:00:00").toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
    for (const [text, cls] of [
      [date, ""],
      [p.method.toUpperCase(), ""],
      [p.note, "text-secondary"],
      [inr(p.amount), "num"],
    ]) {
      const td = document.createElement("td");
      td.textContent = text;
      td.className = cls;
      tr.append(td);
    }
    tr.classList.add("row-flash");
    rows.prepend(tr);
  }

  function updateTotals(student) {
    for (const field of ["total_fee", "paid", "balance"]) {
      const el = document.querySelector(`[data-field="${field}"]`);
      if (el) el.textContent = inr(student[field]);
    }
    balance = student.balance;
    amount.max = balance;
    if (!balance) {
      amount.disabled = true;
      button.disabled = true;
      button.textContent = "Fully paid";
    }
  }

  amount.addEventListener("input", () => showError(amount.value ? amountError() : ""));

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const error = amountError();
    showError(error);
    if (error) return amount.focus();

    button.disabled = true;
    setStatus("Saving…", true);
    try {
      const res = await fetch(form.dataset.api, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          amount: Number(amount.value),
          method: method.value,
          note: note.value,
        }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || "Payment failed.");

      addHistoryRow(body.payment);
      updateTotals(body.student);
      setStatus(`Recorded ${inr(body.payment.amount)}.`, true);
      form.reset();
    } catch (err) {
      setStatus(err.message || "Network error — payment not saved.", false);
    } finally {
      if (balance) button.disabled = false;
    }
  });
})();
