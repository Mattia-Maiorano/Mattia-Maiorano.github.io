/**
 * Academic Scholar Template — Progressive Enhancement Scripts
 * Implements:
 *  1. Two-state color-scheme toggle (system default <-> override)
 *  2. Accessible publication category filtering
 *  3. Native <dialog> BibTeX modal with closedby="any" fallback & clipboard copy
 *  4. Print-to-CV trigger
 */

(() => {
  "use strict";

  const STORAGE_KEY = "color-scheme";
  const colorSchemeMeta = document.querySelector('meta[name="color-scheme"]');
  const darkMediaQuery = window.matchMedia("(prefers-color-scheme: dark)");

  function getStoredTheme() {
    try {
      const value = localStorage.getItem(STORAGE_KEY);
      return value === "light" || value === "dark" ? value : null;
    } catch {
      return null;
    }
  }

  function setStoredTheme(value) {
    try {
      if (value) {
        localStorage.setItem(STORAGE_KEY, value);
      } else {
        localStorage.removeItem(STORAGE_KEY);
      }
    } catch {
      // Ignore storage errors in restricted environments
    }
  }

  function applyThemeMeta(value) {
    if (!colorSchemeMeta) return;
    colorSchemeMeta.content = value === "light" || value === "dark" ? value : "light dark";
  }

  function getSystemScheme() {
    return darkMediaQuery.matches ? "dark" : "light";
  }

  function getRenderedScheme() {
    return getStoredTheme() ?? getSystemScheme();
  }

  // 1. Two-state Color Scheme Toggle
  const themeToggleBtn = document.getElementById("theme-toggle");
  if (themeToggleBtn) {
    themeToggleBtn.addEventListener("click", () => {
      const target = getRenderedScheme() === "dark" ? "light" : "dark";
      const nextStored = target === getSystemScheme() ? null : target;
      setStoredTheme(nextStored);
      applyThemeMeta(nextStored);
    });

    window.addEventListener("storage", (event) => {
      if (event.key === STORAGE_KEY) {
        applyThemeMeta(getStoredTheme());
      }
    });
  }

  // 2. Publication Filtering
  const filterButtons = document.querySelectorAll(".filter-btn[data-filter]");
  const pubCards = document.querySelectorAll("#pub-list .pub-card");
  const pubCount = document.getElementById("pub-count");

  if (filterButtons.length > 0 && pubCards.length > 0) {
    const totalCount = pubCards.length;

    const applyFilter = (filter) => {
      let visibleCount = 0;

      for (const card of pubCards) {
        const matches =
          filter === "all" ||
          (filter === "selected" && card.dataset.selected === "true") ||
          card.dataset.type === filter;

        card.hidden = !matches;
        if (matches) visibleCount += 1;
      }

      for (const btn of filterButtons) {
        btn.setAttribute("aria-pressed", String(btn.dataset.filter === filter));
      }

      if (pubCount) {
        const noun = visibleCount === 1 ? "publication" : "publications";
        pubCount.textContent = `Showing ${visibleCount} of ${totalCount} ${noun}`;
      }
    };

    for (const btn of filterButtons) {
      btn.addEventListener("click", () => {
        applyFilter(btn.dataset.filter || "all");
      });
    }
  }

  // 3. Native <dialog> BibTeX Modal
  const bibtexDialog = document.getElementById("bibtex-dialog");
  const bibtexPaperTitle = document.getElementById("bibtex-paper-title");
  const bibtexCode = document.getElementById("bibtex-code");
  const copyBibtexBtn = document.getElementById("copy-bibtex-btn");
  const copyStatus = document.getElementById("copy-status");

  if (bibtexDialog && bibtexCode) {
    // Fallback for browsers without <dialog closedby="any">
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const isOutside = (event, dialog) => {
        const rect = dialog.getBoundingClientRect();
        return (
          event.clientX < rect.left ||
          event.clientX > rect.right ||
          event.clientY < rect.top ||
          event.clientY > rect.bottom
        );
      };

      let pressedOutside = false;
      bibtexDialog.addEventListener("pointerdown", (event) => {
        pressedOutside = isOutside(event, bibtexDialog);
      });
      bibtexDialog.addEventListener("pointerup", (event) => {
        if (pressedOutside && isOutside(event, bibtexDialog)) {
          bibtexDialog.close();
        }
      });
    }

    bibtexDialog.addEventListener("close", () => {
      bibtexDialog.returnValue = "";
      if (copyStatus) copyStatus.textContent = "";
    });

    for (const trigger of document.querySelectorAll("[data-bibtex-trigger]")) {
      trigger.addEventListener("click", () => {
        if (bibtexPaperTitle) {
          bibtexPaperTitle.textContent = trigger.dataset.bibtexTitle || "";
        }
        bibtexCode.textContent = trigger.dataset.bibtex || "";
        if (copyStatus) copyStatus.textContent = "";
        bibtexDialog.showModal();
      });
    }

    if (copyBibtexBtn) {
      copyBibtexBtn.addEventListener("click", async () => {
        const text = bibtexCode.textContent || "";
        try {
          await navigator.clipboard.writeText(text);
          if (copyStatus) copyStatus.textContent = "Copied to clipboard.";
        } catch {
          if (copyStatus) copyStatus.textContent = "Copy failed — please select and copy manually.";
        }
      });
    }
  }

  // 4. Print / Save as PDF Trigger
  const printBtn = document.getElementById("print-cv-btn");
  if (printBtn) {
    printBtn.addEventListener("click", () => window.print());
  }
})();
