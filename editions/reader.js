const copy = document.getElementById("copy");
const promptText = document.getElementById("prompt-text");
const statusText = document.getElementById("status");
copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(promptText.value);
    statusText.textContent = "Prompt copied.";
  } catch {
    promptText.focus();
    promptText.select();
    statusText.textContent = "Full prompt selected. Use your device’s copy command.";
  }
});
