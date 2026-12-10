/**
 * Student Placement Tracker - Frontend Interactive Behavior
 *
 * Handles:
 * - Responsive mobile sidebar drawer
 * - Accessible modal open/close & Escape key support
 * - Shared delete confirmation modal
 * - Add / Edit / View modal population for Companies, Applications, Interviews,
 *   Preparation Topics, and Interview Notes
 * - Inline status auto-submit controls
 */

document.addEventListener("DOMContentLoaded", () => {
    // -----------------------------------------------------------------------
    // 1. Mobile Sidebar Navigation Toggle
    // -----------------------------------------------------------------------
    const sidebar = document.getElementById("sidebar");
    const sidebarOverlay = document.getElementById("sidebarOverlay");
    const sidebarToggle = document.getElementById("sidebarToggle");

    function closeSidebar() {
        if (sidebar) sidebar.classList.remove("open");
        if (sidebarOverlay) sidebarOverlay.classList.remove("open");
    }

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener("click", () => {
            sidebar.classList.toggle("open");
            if (sidebarOverlay) sidebarOverlay.classList.toggle("open");
        });
    }

    if (sidebarOverlay) {
        sidebarOverlay.addEventListener("click", closeSidebar);
    }

    // -----------------------------------------------------------------------
    // 2. Flash Alert Dismissal
    // -----------------------------------------------------------------------
    document.querySelectorAll(".alert-close").forEach((btn) => {
        btn.addEventListener("click", () => {
            const alertEl = btn.closest(".alert");
            if (alertEl) alertEl.remove();
        });
    });

    // -----------------------------------------------------------------------
    // 3. Generic Modal Open / Close Helpers
    // -----------------------------------------------------------------------
    function openModal(modalId) {
        const modal = document.getElementById(modalId);
        if (!modal) return;
        modal.classList.add("open");
        modal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
    }

    function closeModal(modalId) {
        const modal = document.getElementById(modalId);
        if (!modal) return;
        modal.classList.remove("open");
        modal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
    }

    document.querySelectorAll("[data-close-modal]").forEach((el) => {
        el.addEventListener("click", () => {
            closeModal(el.getAttribute("data-close-modal"));
        });
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            document.querySelectorAll(".modal.open").forEach((modal) => {
                closeModal(modal.id);
            });
            closeSidebar();
            const aiPanelEl = document.getElementById("aiPanel");
            const aiLauncherEl = document.getElementById("aiLauncherBtn");
            if (aiPanelEl && aiPanelEl.classList.contains("open")) {
                aiPanelEl.classList.remove("open");
                aiPanelEl.setAttribute("aria-hidden", "true");
                if (aiLauncherEl) aiLauncherEl.setAttribute("aria-expanded", "false");
            }
        }
    });

    // -----------------------------------------------------------------------
    // 4. Shared Delete Confirmation Modal
    // -----------------------------------------------------------------------
    const deleteForm = document.getElementById("deleteConfirmForm");
    const deleteTitle = document.getElementById("deleteModalTitle");
    const deleteMessage = document.getElementById("deleteModalMessage");

    document.querySelectorAll(".js-delete-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            if (!deleteForm) return;
            deleteForm.action = btn.dataset.deleteUrl || "";
            if (deleteTitle) {
                deleteTitle.textContent = btn.dataset.deleteTitle || "Confirm Deletion";
            }
            if (deleteMessage) {
                deleteMessage.textContent =
                    btn.dataset.deleteMessage ||
                    "Are you sure you want to delete this record? This action cannot be undone.";
            }
            openModal("deleteConfirmModal");
        });
    });

    // -----------------------------------------------------------------------
    // 5. Auto-Submit Inline Status Dropdowns
    // -----------------------------------------------------------------------
    document.querySelectorAll(".js-auto-submit").forEach((select) => {
        select.addEventListener("change", () => {
            const form = select.closest("form");
            if (form) form.submit();
        });
    });

    // -----------------------------------------------------------------------
    // 6. Company Add / Edit Modal
    // -----------------------------------------------------------------------
    const companyForm = document.getElementById("companyForm");
    const companyModalTitle = document.getElementById("companyModalTitle");
    const companySubmitBtn = document.getElementById("companySubmitBtn");

    function openAddCompany() {
        if (!companyForm) return;
        companyForm.reset();
        companyForm.action = "/companies/add";
        if (companyModalTitle) companyModalTitle.textContent = "Add New Company";
        if (companySubmitBtn) companySubmitBtn.textContent = "Save Company";
        openModal("companyModal");
    }

    const openAddCompanyBtn = document.getElementById("openAddCompanyBtn");
    const emptyAddCompanyBtn = document.getElementById("emptyAddCompanyBtn");
    if (openAddCompanyBtn) openAddCompanyBtn.addEventListener("click", openAddCompany);
    if (emptyAddCompanyBtn) emptyAddCompanyBtn.addEventListener("click", openAddCompany);

    document.querySelectorAll(".js-edit-company").forEach((btn) => {
        btn.addEventListener("click", () => {
            if (!companyForm) return;
            const record = JSON.parse(btn.dataset.record || "{}");
            companyForm.action = btn.dataset.action || "";
            if (companyModalTitle) companyModalTitle.textContent = "Edit Company";
            if (companySubmitBtn) companySubmitBtn.textContent = "Update Company";

            document.getElementById("companyName").value = record.name || "";
            document.getElementById("companyRole").value = record.job_role || "";
            document.getElementById("companyLocation").value = record.location || "";
            document.getElementById("companyJobType").value = record.job_type || "Full-time";
            document.getElementById("companyPackage").value = record.package || "";
            document.getElementById("companyDeadline").value = record.deadline || "";
            document.getElementById("companyEligibility").value = record.eligibility || "";
            document.getElementById("companyDescription").value = record.description || "";
            document.getElementById("companyNotes").value = record.notes || "";

            openModal("companyModal");
        });
    });

    // -----------------------------------------------------------------------
    // 7. Job Application Add / Edit Modal
    // -----------------------------------------------------------------------
    const applicationForm = document.getElementById("applicationForm");
    const applicationModalTitle = document.getElementById("applicationModalTitle");
    const applicationSubmitBtn = document.getElementById("applicationSubmitBtn");
    const appCompanySelect = document.getElementById("appCompanyId");
    const appJobRoleInput = document.getElementById("appJobRole");
    const appPackageInput = document.getElementById("appPackage");
    const appDateInput = document.getElementById("appDate");
    let isEditingApplication = false;

    function openAddApplication() {
        if (!applicationForm) return;
        isEditingApplication = false;
        applicationForm.reset();
        applicationForm.action = "/applications/add";
        if (appDateInput && appDateInput.dataset.defaultDate) {
            appDateInput.value = appDateInput.dataset.defaultDate;
        }
        if (applicationModalTitle) applicationModalTitle.textContent = "Add Job Application";
        if (applicationSubmitBtn) applicationSubmitBtn.textContent = "Save Application";
        openModal("applicationModal");
    }

    const openAddAppBtn = document.getElementById("openAddApplicationBtn");
    const emptyAddAppBtn = document.getElementById("emptyAddApplicationBtn");
    if (openAddAppBtn) openAddAppBtn.addEventListener("click", openAddApplication);
    if (emptyAddAppBtn) emptyAddAppBtn.addEventListener("click", openAddApplication);

    // Auto-fill role & package from selected company when adding a new application
    if (appCompanySelect) {
        appCompanySelect.addEventListener("change", () => {
            if (isEditingApplication) return;
            const selected = appCompanySelect.options[appCompanySelect.selectedIndex];
            if (!selected || !selected.value) return;
            if (appJobRoleInput && !appJobRoleInput.value.trim()) {
                appJobRoleInput.value = selected.dataset.role || "";
            }
            if (appPackageInput && !appPackageInput.value.trim()) {
                appPackageInput.value = selected.dataset.package || "";
            }
        });
    }

    document.querySelectorAll(".js-edit-application").forEach((btn) => {
        btn.addEventListener("click", () => {
            if (!applicationForm) return;
            isEditingApplication = true;
            const record = JSON.parse(btn.dataset.record || "{}");
            applicationForm.action = btn.dataset.action || "";
            if (applicationModalTitle) applicationModalTitle.textContent = "Edit Job Application";
            if (applicationSubmitBtn) applicationSubmitBtn.textContent = "Update Application";

            if (appCompanySelect) appCompanySelect.value = String(record.company_id || "");
            if (appJobRoleInput) appJobRoleInput.value = record.job_role || "";
            if (appDateInput) appDateInput.value = record.application_date || "";
            document.getElementById("appStatus").value = record.status || "Applied";
            if (appPackageInput) appPackageInput.value = record.package || "";
            document.getElementById("appNotes").value = record.notes || "";

            openModal("applicationModal");
        });
    });

    // -----------------------------------------------------------------------
    // 8. Interview Add / Edit Modal
    // -----------------------------------------------------------------------
    const interviewForm = document.getElementById("interviewForm");
    const interviewModalTitle = document.getElementById("interviewModalTitle");
    const interviewSubmitBtn = document.getElementById("interviewSubmitBtn");
    const ivCompanySelect = document.getElementById("ivCompanyId");
    const ivJobRoleInput = document.getElementById("ivJobRole");
    const ivDateInput = document.getElementById("ivDate");
    let isEditingInterview = false;

    function openAddInterview() {
        if (!interviewForm) return;
        isEditingInterview = false;
        interviewForm.reset();
        interviewForm.action = "/interviews/add";
        if (ivDateInput && ivDateInput.dataset.defaultDate) {
            ivDateInput.value = ivDateInput.dataset.defaultDate;
        }
        document.getElementById("ivTime").value = "10:00";
        document.getElementById("ivResult").value = "Pending";
        if (interviewModalTitle) interviewModalTitle.textContent = "Schedule Interview";
        if (interviewSubmitBtn) interviewSubmitBtn.textContent = "Save Interview";
        openModal("interviewModal");
    }

    const openAddIvBtn = document.getElementById("openAddInterviewBtn");
    const emptyAddIvBtn = document.getElementById("emptyAddInterviewBtn");
    if (openAddIvBtn) openAddIvBtn.addEventListener("click", openAddInterview);
    if (emptyAddIvBtn) emptyAddIvBtn.addEventListener("click", openAddInterview);

    if (ivCompanySelect) {
        ivCompanySelect.addEventListener("change", () => {
            if (isEditingInterview) return;
            const selected = ivCompanySelect.options[ivCompanySelect.selectedIndex];
            if (!selected || !selected.value) return;
            if (ivJobRoleInput && !ivJobRoleInput.value.trim()) {
                ivJobRoleInput.value = selected.dataset.role || "";
            }
        });
    }

    document.querySelectorAll(".js-edit-interview").forEach((btn) => {
        btn.addEventListener("click", () => {
            if (!interviewForm) return;
            isEditingInterview = true;
            const record = JSON.parse(btn.dataset.record || "{}");
            interviewForm.action = btn.dataset.action || "";
            if (interviewModalTitle) interviewModalTitle.textContent = "Edit Interview";
            if (interviewSubmitBtn) interviewSubmitBtn.textContent = "Update Interview";

            if (ivCompanySelect) ivCompanySelect.value = String(record.company_id || "");
            if (ivJobRoleInput) ivJobRoleInput.value = record.job_role || "";
            document.getElementById("ivRound").value = record.interview_round || "Technical Round 1";
            document.getElementById("ivMode").value = record.interview_mode || "Online";
            if (ivDateInput) ivDateInput.value = record.interview_date || "";
            document.getElementById("ivTime").value = record.interview_time || "10:00";
            document.getElementById("ivLink").value = record.meeting_link || "";
            document.getElementById("ivResult").value = record.result || "Pending";
            document.getElementById("ivNotes").value = record.notes || "";

            openModal("interviewModal");
        });
    });

    // -----------------------------------------------------------------------
    // 9. Preparation Topic Add / Edit Modal
    // -----------------------------------------------------------------------
    const prepForm = document.getElementById("preparationForm");
    const prepModalTitle = document.getElementById("prepModalTitle");
    const prepSubmitBtn = document.getElementById("prepSubmitBtn");

    function openAddPrep() {
        if (!prepForm) return;
        prepForm.reset();
        prepForm.action = "/preparation/add";
        document.getElementById("prepPriority").value = "Medium";
        document.getElementById("prepStatus").value = "Not Started";
        if (prepModalTitle) prepModalTitle.textContent = "Add Preparation Topic";
        if (prepSubmitBtn) prepSubmitBtn.textContent = "Save Topic";
        openModal("preparationModal");
    }

    const openAddPrepBtn = document.getElementById("openAddPrepBtn");
    const emptyAddPrepBtn = document.getElementById("emptyAddPrepBtn");
    if (openAddPrepBtn) openAddPrepBtn.addEventListener("click", openAddPrep);
    if (emptyAddPrepBtn) emptyAddPrepBtn.addEventListener("click", openAddPrep);

    document.querySelectorAll(".js-edit-prep").forEach((btn) => {
        btn.addEventListener("click", () => {
            if (!prepForm) return;
            const record = JSON.parse(btn.dataset.record || "{}");
            prepForm.action = btn.dataset.action || "";
            if (prepModalTitle) prepModalTitle.textContent = "Edit Preparation Topic";
            if (prepSubmitBtn) prepSubmitBtn.textContent = "Update Topic";

            document.getElementById("prepCategory").value = record.category || "Python Programming";
            document.getElementById("prepTitle").value = record.title || "";
            document.getElementById("prepStatus").value = record.status || "Not Started";
            document.getElementById("prepPriority").value = record.priority || "Medium";
            document.getElementById("prepTargetDate").value = record.target_date || "";
            document.getElementById("prepNotes").value = record.notes || "";

            openModal("preparationModal");
        });
    });

    // -----------------------------------------------------------------------
    // 10. Interview Notes View / Add / Edit Modals
    // -----------------------------------------------------------------------
    const noteForm = document.getElementById("noteForm");
    const noteModalTitle = document.getElementById("noteModalTitle");
    const noteSubmitBtn = document.getElementById("noteSubmitBtn");

    function openAddNote() {
        if (!noteForm) return;
        noteForm.reset();
        noteForm.action = "/notes/add";
        if (noteModalTitle) noteModalTitle.textContent = "Create Interview Note";
        if (noteSubmitBtn) noteSubmitBtn.textContent = "Save Note";
        openModal("noteModal");
    }

    const openAddNoteBtn = document.getElementById("openAddNoteBtn");
    const emptyAddNoteBtn = document.getElementById("emptyAddNoteBtn");
    if (openAddNoteBtn) openAddNoteBtn.addEventListener("click", openAddNote);
    if (emptyAddNoteBtn) emptyAddNoteBtn.addEventListener("click", openAddNote);

    document.querySelectorAll(".js-edit-note").forEach((btn) => {
        btn.addEventListener("click", () => {
            if (!noteForm) return;
            const record = JSON.parse(btn.dataset.record || "{}");
            noteForm.action = btn.dataset.action || "";
            if (noteModalTitle) noteModalTitle.textContent = "Edit Interview Note";
            if (noteSubmitBtn) noteSubmitBtn.textContent = "Update Note";

            document.getElementById("noteTitle").value = record.title || "";
            document.getElementById("noteCategory").value = record.category || "General Notes";
            document.getElementById("noteContent").value = record.content || "";

            openModal("noteModal");
        });
    });

    document.querySelectorAll(".js-view-note").forEach((btn) => {
        btn.addEventListener("click", () => {
            const record = JSON.parse(btn.dataset.record || "{}");
            document.getElementById("viewNoteCategory").textContent = record.category || "";
            document.getElementById("viewNoteTitle").textContent = record.title || "";
            document.getElementById("viewNoteContent").textContent = record.content || "";
            document.getElementById("viewNoteCreated").textContent =
                record.created_at ? `Created: ${record.created_at}` : "";
            document.getElementById("viewNoteUpdated").textContent =
                record.updated_at ? `Last Updated: ${record.updated_at}` : "";
            openModal("viewNoteModal");
        });
    });

    // -----------------------------------------------------------------------
    // 11. Day / Night Mode Toggle with Persistence
    // -----------------------------------------------------------------------
    function syncThemeLabels() {
        const isDark = document.documentElement.getAttribute("data-theme") === "dark";
        document.querySelectorAll(".js-theme-label").forEach((label) => {
            label.textContent = isDark ? "Day Mode" : "Night Mode";
        });
    }

    syncThemeLabels();

    document.querySelectorAll(".js-theme-toggle").forEach((btn) => {
        btn.addEventListener("click", () => {
            const currentlyDark = document.documentElement.getAttribute("data-theme") === "dark";
            const nextTheme = currentlyDark ? "light" : "dark";
            if (nextTheme === "dark") {
                document.documentElement.setAttribute("data-theme", "dark");
            } else {
                document.documentElement.removeAttribute("data-theme");
            }
            try {
                localStorage.setItem("spt_theme", nextTheme);
            } catch (err) {
                // Ignore storage errors if blocked
            }
            syncThemeLabels();
        });
    });

    // -----------------------------------------------------------------------
    // 12. Smooth Screen Transition Animations on Navigation
    // -----------------------------------------------------------------------
    const contentWrapper = document.querySelector(".content-wrapper");

    window.addEventListener("pageshow", () => {
        if (contentWrapper) {
            contentWrapper.classList.remove("page-leaving");
        }
    });

    document.addEventListener("click", (event) => {
        const link = event.target.closest("a[href]");
        if (!link || !contentWrapper) return;
        if (
            event.defaultPrevented ||
            event.button !== 0 ||
            event.metaKey ||
            event.ctrlKey ||
            event.shiftKey ||
            event.altKey
        ) {
            return;
        }
        if (link.target === "_blank" || link.hasAttribute("download")) return;

        const href = link.getAttribute("href");
        if (!href || href.startsWith("#") || href.startsWith("javascript:")) return;

        const targetUrl = new URL(link.href, window.location.origin);
        if (targetUrl.origin !== window.location.origin) return;
        if (targetUrl.href === window.location.href) return;

        // Respect user reduced-motion preference
        if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

        event.preventDefault();
        closeSidebar();
        contentWrapper.classList.add("page-leaving");
        window.setTimeout(() => {
            window.location.href = targetUrl.href;
        }, 150);
    });

    // -----------------------------------------------------------------------
    // 13. Floating Local AI Support Assistant
    // -----------------------------------------------------------------------
    const aiLauncherBtn = document.getElementById("aiLauncherBtn");
    const aiPanel = document.getElementById("aiPanel");
    const aiCloseBtn = document.getElementById("aiCloseBtn");
    const aiForm = document.getElementById("aiForm");
    const aiInput = document.getElementById("aiInput");
    const aiMessages = document.getElementById("aiMessages");
    const aiSuggestions = document.getElementById("aiSuggestions");
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');

    function toggleAiPanel(forceOpen) {
        if (!aiPanel || !aiLauncherBtn) return;
        const shouldOpen =
            typeof forceOpen === "boolean"
                ? forceOpen
                : !aiPanel.classList.contains("open");
        aiPanel.classList.toggle("open", shouldOpen);
        aiPanel.setAttribute("aria-hidden", shouldOpen ? "false" : "true");
        aiLauncherBtn.setAttribute("aria-expanded", shouldOpen ? "true" : "false");
        if (shouldOpen && aiInput) {
            window.setTimeout(() => aiInput.focus(), 120);
        }
    }

    if (aiLauncherBtn) {
        aiLauncherBtn.addEventListener("click", () => toggleAiPanel());
    }
    if (aiCloseBtn) {
        aiCloseBtn.addEventListener("click", () => toggleAiPanel(false));
    }

    function appendFormattedText(container, text) {
        // Safely render **bold** markers using DOM text nodes (no raw HTML injection)
        const parts = String(text || "").split(/(\*\*[^*]+\*\*)/g);
        parts.forEach((part) => {
            if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
                const strong = document.createElement("strong");
                strong.textContent = part.slice(2, -2);
                container.appendChild(strong);
            } else {
                container.appendChild(document.createTextNode(part));
            }
        });
    }

    function appendAiMessage(sender, text, actionLabel, actionUrl) {
        if (!aiMessages) return;
        const msgWrap = document.createElement("div");
        msgWrap.className = `ai-msg ${sender === "user" ? "ai-msg-user" : "ai-msg-bot"}`;

        const bubble = document.createElement("div");
        bubble.className = "ai-bubble";
        appendFormattedText(bubble, text);

        if (sender === "bot" && actionLabel && actionUrl) {
            const actionWrap = document.createElement("div");
            const actionLink = document.createElement("a");
            actionLink.className = "ai-action-link";
            actionLink.href = actionUrl;
            actionLink.textContent = `${actionLabel} →`;
            actionWrap.appendChild(actionLink);
            bubble.appendChild(actionWrap);
        }

        msgWrap.appendChild(bubble);
        aiMessages.appendChild(msgWrap);
        aiMessages.scrollTo({ top: aiMessages.scrollHeight, behavior: "smooth" });
    }

    function showPacmanAnimation() {
        if (!aiMessages) return null;
        const wrap = document.createElement("div");
        wrap.className = "ai-msg ai-msg-bot";

        const stage = document.createElement("div");
        stage.className = "pacman-stage";
        stage.setAttribute("aria-label", "Pacman AI is preparing your answer");
        stage.innerHTML = `
            <div class="pacman-lane">
                <div class="pacman-runner">
                    <span class="pac-top"></span>
                    <span class="pac-bottom"></span>
                    <span class="pac-eye"></span>
                </div>
                <span class="pacman-pellet p1"></span>
                <span class="pacman-pellet p2"></span>
                <span class="pacman-pellet p3"></span>
                <span class="pacman-pellet p4"></span>
                <span class="pacman-pellet power"></span>
                <span class="pacman-ghost" aria-hidden="true">
                    <svg width="16" height="17" viewBox="0 0 16 18" fill="none">
                        <path d="M8 1C4.13 1 1 4.13 1 8V16.5L3.5 14.5L5.8 16.5L8 14.5L10.2 16.5L12.5 14.5L15 16.5V8C15 4.13 11.87 1 8 1Z" fill="#38BDF8"/>
                        <circle cx="5.5" cy="7.5" r="1.4" fill="#FFFFFF"/>
                        <circle cx="10.5" cy="7.5" r="1.4" fill="#FFFFFF"/>
                        <circle cx="5.9" cy="7.5" r="0.7" fill="#0F172A"/>
                        <circle cx="10.9" cy="7.5" r="0.7" fill="#0F172A"/>
                    </svg>
                </span>
            </div>
            <div class="pacman-status-text">
                <span>Waka-waka! Chomping data...</span>
                <span>AI</span>
            </div>
        `;

        wrap.appendChild(stage);
        aiMessages.appendChild(wrap);
        aiMessages.scrollTo({ top: aiMessages.scrollHeight, behavior: "smooth" });
        return wrap;
    }

    function renderSuggestions(list) {
        if (!aiSuggestions || !Array.isArray(list)) return;
        aiSuggestions.innerHTML = "";
        list.forEach((promptText) => {
            const chip = document.createElement("button");
            chip.type = "button";
            chip.className = "ai-chip";
            chip.dataset.prompt = promptText;
            chip.textContent = promptText;
            aiSuggestions.appendChild(chip);
        });
    }

    const aiSendBtn = document.getElementById("aiSendBtn");
    let isAskingAssistant = false;

    function sleep(ms) {
        return new Promise((resolve) => window.setTimeout(resolve, ms));
    }

    async function askAssistant(promptText) {
        const cleanPrompt = (promptText || "").trim();
        if (!cleanPrompt || isAskingAssistant) return;

        isAskingAssistant = true;
        if (aiSendBtn) aiSendBtn.disabled = true;

        appendAiMessage("user", cleanPrompt);
        const pacmanEl = showPacmanAnimation();
        const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        const animDelayMs = reducedMotion ? 100 : 860;

        try {
            const fetchPromise = fetch("/api/assistant", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": csrfMeta ? csrfMeta.getAttribute("content") : "",
                },
                body: JSON.stringify({
                    message: cleanPrompt,
                    current_page: document.body.dataset.activePage || "dashboard",
                }),
            });

            const [response] = await Promise.all([fetchPromise, sleep(animDelayMs)]);
            const data = await response.json();
            if (pacmanEl) pacmanEl.remove();

            if (!response.ok) {
                appendAiMessage("bot", data.error || "Sorry, I could not process that request.");
                return;
            }

            appendAiMessage("bot", data.reply, data.action_label, data.action_url);
            if (data.suggestions) {
                renderSuggestions(data.suggestions);
            }
        } catch (err) {
            if (pacmanEl) pacmanEl.remove();
            appendAiMessage("bot", "Connection error reaching Pacman AI. Please check that Flask is running.");
        } finally {
            isAskingAssistant = false;
            if (aiSendBtn) aiSendBtn.disabled = false;
        }
    }

    if (aiForm && aiInput) {
        aiForm.addEventListener("submit", (event) => {
            event.preventDefault();
            const text = aiInput.value.trim();
            if (!text) return;
            aiInput.value = "";
            askAssistant(text);
        });
    }

    if (aiSuggestions) {
        aiSuggestions.addEventListener("click", (event) => {
            const chip = event.target.closest(".ai-chip");
            if (!chip) return;
            askAssistant(chip.dataset.prompt || chip.textContent);
        });
    }
});

