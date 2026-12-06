// Finding an example, and remembering the language chosen. The page reads the
// same without this: the list and every example are there already.

const find = document.getElementById("find");
const none = document.getElementById("none");
const examples = [...document.querySelectorAll(".example")];

// Show the examples that hold every word typed, and the topics that have any.
function filter() {
  const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
  const shown = new Set();
  for (const example of examples) {
    example.hidden = !words.every((word) => example.dataset.search.includes(word));
    if (!example.hidden) shown.add(example.id);
  }
  for (const item of document.querySelectorAll(".index li")) {
    item.hidden = !shown.has(item.dataset.example);
  }
  for (const section of document.querySelectorAll(".index section, section.topic")) {
    section.hidden = !section.querySelector("li:not([hidden]), .example:not([hidden])");
  }
  none.hidden = shown.size > 0;
}

find.hidden = false;
find.addEventListener("input", filter);
// A browser can bring back what was typed before a reload.
filter();

// "/" goes to the box, unless something is being typed already.
document.addEventListener("keydown", (event) => {
  if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.target.matches("input:not([type=radio], [type=checkbox]), textarea")) return;
  event.preventDefault();
  find.focus();
});

const choices = [...document.querySelectorAll("[name=vs]")];
try {
  const chosen = choices.find((choice) => choice.value === localStorage.getItem("vs"));
  if (chosen) chosen.checked = true;
} catch {}
for (const choice of choices) {
  choice.addEventListener("change", () => {
    try {
      localStorage.setItem("vs", choice.value);
    } catch {}
  });
}
