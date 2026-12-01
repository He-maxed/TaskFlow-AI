document.addEventListener("DOMContentLoaded", () => {
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute("content") || "";
  const alertBox = document.getElementById("kanbanStatusAlert");
  let draggedCard = null;

  function showError(msg) {
    if (!alertBox) return;
    alertBox.textContent = msg;
    alertBox.classList.remove("d-none");
  }

  function updateColumnCounts() {
    document.querySelectorAll(".kanban-column").forEach((col) => {
      const count = col.querySelectorAll(".kanban-card").length;
      const badge = col.querySelector(".column-count");
      if (badge) badge.textContent = count;
    });
  }

  async function persistStatus(updateUrl, newStatus) {
    const response = await fetch(updateUrl, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
      },
      body: JSON.stringify({ status: newStatus }),
    });
    if (!response.ok) {
      throw new Error("Failed to update task status.");
    }
  }

  document.querySelectorAll(".kanban-card").forEach((card) => {
    card.addEventListener("dragstart", () => {
      draggedCard = card;
    });
    card.addEventListener("dragend", () => {
      draggedCard = null;
    });
  });

  document.querySelectorAll(".kanban-column").forEach((col) => {
    col.addEventListener("dragover", (event) => {
      event.preventDefault();
      col.classList.add("drag-over");
    });

    col.addEventListener("dragleave", () => {
      col.classList.remove("drag-over");
    });

    col.addEventListener("drop", async (event) => {
      event.preventDefault();
      col.classList.remove("drag-over");
      if (!draggedCard) return;

      const targetStatus = col.dataset.status;
      const itemsContainer = col.querySelector(".kanban-items");
      const updateUrl = draggedCard.dataset.updateUrl;
      const previousParent = draggedCard.parentElement;

      itemsContainer.querySelector(".empty-placeholder")?.remove();
      itemsContainer.appendChild(draggedCard);
      const select = draggedCard.querySelector(".status-select");
      if (select) select.value = targetStatus;
      updateColumnCounts();

      try {
        await persistStatus(updateUrl, targetStatus);
      } catch (err) {
        previousParent.appendChild(draggedCard);
        updateColumnCounts();
        showError(err.message);
      }
    });
  });

  document.querySelectorAll(".status-select").forEach((select) => {
    select.addEventListener("change", async () => {
      const newStatus = select.value;
      const card = select.closest(".kanban-card");
      const targetContainer = document.querySelector(`.kanban-items[data-status="${newStatus}"]`);
      try {
        await persistStatus(select.dataset.updateUrl, newStatus);
        if (targetContainer && card) {
          targetContainer.querySelector(".empty-placeholder")?.remove();
          targetContainer.appendChild(card);
          updateColumnCounts();
        }
      } catch (err) {
        showError(err.message);
      }
    });
  });
});
