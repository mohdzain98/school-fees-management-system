/**
 * Live search and class filter for the students table.
 *
 * Upgrades the plain GET form on /students/: typing or changing the class
 * queries /api/students (debounced), redraws the rows and keeps the URL in
 * sync so results can be bookmarked. Without JS the form still works.
 */
(() => {
  "use strict";

  const form = document.getElementById("student-filter");
  if (!form) return;

  const search = document.getElementById("student-search");
  const classSelect = document.getElementById("class-filter");
  const tbody = document.getElementById("student-rows");
  const count = document.getElementById("result-count");
  const detailUrl = (id) => form.dataset.detailUrl.replace(/0$/, String(id));
  const inr = (n) => "₹" + Number(n).toLocaleString("en-IN");

  document.getElementById("filter-submit").hidden = true;

  let timer = null;
  let controller = null;

  function cell(text, className = "") {
    const td = document.createElement("td");
    td.textContent = text;
    if (className) td.className = className;
    return td;
  }

  function renderRow(s) {
    const tr = document.createElement("tr");
    const nameCell = document.createElement("td");
    const link = document.createElement("a");
    link.href = detailUrl(s.id);
    link.textContent = s.name;
    const father = document.createElement("span");
    father.className = "d-block small text-secondary";
    father.textContent = s.father_name;
    nameCell.append(link, father);

    tr.append(
      cell(s.roll_no),
      nameCell,
      cell(s.class_name),
      cell(inr(s.total_fee), "num"),
      cell(inr(s.paid), "num text-collected"),
      s.balance
        ? cell(inr(s.balance), "num text-pending")
        : cell("Paid", "num text-secondary"),
    );
    return tr;
  }

  function render(students) {
    if (!students.length) {
      const tr = document.createElement("tr");
      const td = cell("No students match.", "text-secondary");
      td.colSpan = 6;
      tr.append(td);
      tbody.replaceChildren(tr);
    } else {
      tbody.replaceChildren(...students.map(renderRow));
    }
    count.textContent = `${students.length} student${students.length === 1 ? "" : "s"}`;
  }

  async function refresh() {
    const params = new URLSearchParams();
    if (search.value.trim()) params.set("q", search.value.trim());
    if (classSelect.value) params.set("class_id", classSelect.value);

    controller?.abort(); // drop stale responses from earlier keystrokes
    controller = new AbortController();
    tbody.setAttribute("aria-busy", "true");
    try {
      const res = await fetch(`${form.dataset.api}?${params}`, { signal: controller.signal });
      if (!res.ok) throw new Error(res.statusText);
      render(await res.json());
      history.replaceState(null, "", params.size ? `?${params}` : location.pathname);
    } catch (err) {
      if (err.name !== "AbortError") count.textContent = "Search failed — try again";
    } finally {
      tbody.removeAttribute("aria-busy");
    }
  }

  search.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(refresh, 200);
  });
  classSelect.addEventListener("change", refresh);
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    refresh();
  });
})();
