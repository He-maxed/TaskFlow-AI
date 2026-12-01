document.addEventListener("DOMContentLoaded", () => {
  const predictBtn = document.getElementById("predictPriorityBtn");
  const descriptionInput = document.getElementById("id_description");
  const prioritySelect = document.getElementById("id_priority");
  const hiddenPredicted = document.getElementById("id_ai_predicted_priority");
  const hiddenConfidence = document.getElementById("id_ai_confidence");
  const hiddenModelVersion = document.getElementById("id_ai_model_version");
  const banner = document.getElementById("aiPredictionBanner");
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute("content") || "";

  if (!predictBtn || !descriptionInput || !prioritySelect || !banner) return;

  function showBanner(type, message) {
    banner.className = `alert alert-${type} py-2 px-3 small mt-2 mb-0`;
    banner.textContent = message;
  }

  predictBtn.addEventListener("click", async () => {
    const description = descriptionInput.value.trim();
    if (!description) {
      showBanner("warning", "Please enter a task description first.");
      return;
    }

    predictBtn.disabled = true;
    predictBtn.textContent = "Predicting...";

    try {
      const response = await fetch(predictBtn.dataset.predictUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({ description }),
      });

      const data = await response.json();
      if (!response.ok || !data.available) {
        showBanner("warning", data.error || "AI service unavailable. Please select priority manually.");
        return;
      }

      const pct = (data.confidence * 100).toFixed(1);
      prioritySelect.value = data.predicted_priority;
      if (hiddenPredicted) hiddenPredicted.value = data.predicted_priority;
      if (hiddenConfidence) hiddenConfidence.value = data.confidence;
      if (hiddenModelVersion) hiddenModelVersion.value = data.model_version || "1.0.0";

      showBanner(
        "info",
        `AI Recommendation: ${data.predicted_priority} (${pct}% confidence). You may keep or override this selection.`
      );
    } catch (_err) {
      showBanner("warning", "Network error reaching AI service. Please select priority manually.");
    } finally {
      predictBtn.disabled = false;
      predictBtn.textContent = "Predict Priority with AI";
    }
  });
});
