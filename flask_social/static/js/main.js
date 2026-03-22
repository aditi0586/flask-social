// ── Character counter for post compose box ────────────────────────────
const textarea  = document.getElementById("postContent");
const charCount = document.getElementById("charCount");

if (textarea && charCount) {
  const update = () => {
    const len = textarea.value.length;
    charCount.textContent = len;
    charCount.parentElement.classList.toggle("warn", len >= 250);
  };
  textarea.addEventListener("input", update);
  update();
}

// ── Auto-dismiss flash messages after 4 seconds ───────────────────────
document.querySelectorAll(".flash").forEach(el => {
  setTimeout(() => {
    el.style.transition = "opacity 0.4s ease";
    el.style.opacity    = "0";
    setTimeout(() => el.remove(), 400);
  }, 4000);
});
