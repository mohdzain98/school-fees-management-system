/**
 * Live checks and automatic totals for the add/edit student form.
 *
 * Picking a class fills in its standard fee (unless you already typed your
 * own) and shows the roll-number prefix. Fee fields are checked as you type,
 * the remaining balance is shown live, and invalid forms can't be submitted.
 * The server repeats every check, so this is only for faster feedback.
 */
(() => {
  "use strict";

  const form = document.getElementById("fee-form");
  if (!form) return;

  const $ = (id) => document.getElementById(id);
  const classSelect = $("class_id");
  const totalFee = $("total_fee");
  const firstPayment = $("first_payment"); // only on the add form
  const aadhaar = $("aadhaar");
  const prefix = $("roll-prefix");
  const totals = $("fee-totals");
  const alreadyPaid = Number(form.dataset.paid || 0);
  const inr = (n) => "₹" + Number(n).toLocaleString("en-IN");

  let feeTouched = totalFee.value !== "";

  function setError(input, message) {
    input.setCustomValidity(message);
    input.classList.toggle("is-invalid", Boolean(message));
    const feedback = input.parentElement.querySelector(".invalid-feedback");
    if (feedback) feedback.textContent = message;
  }

  function wholeNumber(input) {
    return input.value.trim() === "" ? NaN : Number(input.value);
  }

  function onClassChange() {
    const option = classSelect.selectedOptions[0];
    prefix.textContent = option?.dataset.grade ? `${option.dataset.grade}-` : "#";
    if (option?.dataset.fee && !feeTouched) totalFee.value = option.dataset.fee;
    update();
  }

  function update() {
    const digits = aadhaar.value.replace(/\s/g, "");
    setError(
      aadhaar,
      digits && !/^\d{12}$/.test(digits) ? "Aadhaar number must be 12 digits." : "",
    );

    const total = wholeNumber(totalFee);
    let totalError = "";
    if (!Number.isInteger(total) || total < 0) totalError = "Enter the fee in whole rupees.";
    else if (total < alreadyPaid) totalError = `Can't be less than ${inr(alreadyPaid)} already paid.`;
    setError(totalFee, totalFee.value ? totalError : "");

    let paying = alreadyPaid;
    if (firstPayment) {
      const first = firstPayment.value === "" ? 0 : Number(firstPayment.value);
      let firstError = "";
      if (!Number.isInteger(first) || first < 0) firstError = "Enter a whole amount.";
      else if (Number.isInteger(total) && first > total) firstError = "More than the total fee.";
      setError(firstPayment, firstError);
      paying = firstError ? 0 : first;
    }

    if (Number.isInteger(total) && !totalError) {
      const remaining = total - paying;
      const label = firstPayment ? "Paying now" : "Paid so far";
      totals.innerHTML = "";
      totals.append(
        `Total ${inr(total)} · ${label} `,
        Object.assign(document.createElement("strong"), {
          className: "text-collected",
          textContent: inr(paying),
        }),
        " · Remaining ",
        Object.assign(document.createElement("strong"), {
          className: remaining ? "text-pending" : "text-secondary",
          textContent: remaining ? inr(remaining) : "nothing",
        }),
      );
    } else {
      totals.textContent = "";
    }
  }

  totalFee.addEventListener("input", () => {
    feeTouched = totalFee.value !== "";
    update();
  });
  classSelect.addEventListener("change", onClassChange);
  [aadhaar, firstPayment].forEach((el) => el?.addEventListener("input", update));

  form.addEventListener("submit", (e) => {
    update();
    if (!form.checkValidity()) {
      e.preventDefault();
      form.classList.add("was-validated");
      form.querySelector(":invalid")?.focus();
    }
  });

  onClassChange();
})();
