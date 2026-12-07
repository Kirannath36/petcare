document.addEventListener("DOMContentLoaded", () => {
    const dashboard = document.querySelector("[data-dashboard-refresh]");
    if (dashboard) {
        const status = document.querySelector("[data-dashboard-refresh-status]");
        const petCount = dashboard.querySelector("[data-dashboard-pet-count]");
        const appointmentCount = dashboard.querySelector("[data-dashboard-appointment-count]");
        const appointmentsList = document.querySelector("[data-dashboard-appointments]");
        const petsList = document.querySelector("[data-dashboard-pets]");
        let isRefreshing = false;

        const createElement = (tagName, className, text) => {
            const element = document.createElement(tagName);
            if (className) element.className = className;
            if (text) element.textContent = text;
            return element;
        };

        const renderEmptyState = (container, icon, title, copy, linkText, href) => {
            const empty = createElement("div", "empty-state");
            const iconElement = createElement("span", "", icon);
            iconElement.setAttribute("aria-hidden", "true");
            empty.append(
                iconElement,
                createElement("h3", "", title),
                createElement("p", "", copy),
            );
            const link = createElement("a", "text-link", linkText);
            link.href = href;
            empty.append(link);
            container.replaceChildren(empty);
        };

        const renderAppointments = (items) => {
            if (!appointmentsList) return;
            if (items.length === 0) {
                renderEmptyState(
                    appointmentsList,
                    "✦",
                    "Nothing on the calendar yet",
                    "Book a visit and we’ll keep it here for you.",
                    "Schedule a visit →",
                    dashboard.getAttribute("data-dashboard-appointment-create"),
                );
                return;
            }

            const fragment = document.createDocumentFragment();
            items.forEach((appointment) => {
                const item = createElement("article", "dashboard-list-item");
                const date = createElement("div", "date-tile");
                date.append(
                    createElement("strong", "", appointment.day),
                    createElement("span", "", appointment.month),
                );
                const copy = createElement("div", "list-item-copy");
                copy.append(
                    createElement("h3", "", appointment.service),
                );
                const details = createElement("p");
                details.append(
                    document.createTextNode(appointment.pet_name),
                    document.createTextNode(" · "),
                    document.createTextNode(appointment.time),
                );
                copy.append(details);
                const edit = createElement("a", "icon-link", "→");
                edit.href = appointment.edit_url;
                edit.setAttribute(
                    "aria-label",
                    `Edit ${appointment.service} for ${appointment.pet_name}`,
                );
                item.append(date, copy, edit);
                fragment.append(item);
            });
            appointmentsList.replaceChildren(fragment);
        };

        const renderPets = (items) => {
            if (!petsList) return;
            if (items.length === 0) {
                renderEmptyState(
                    petsList,
                    "♡",
                    "Introduce us to your pet",
                    "Add their details to make booking care easier.",
                    "Add your first pet →",
                    dashboard.getAttribute("data-dashboard-pet-create"),
                );
                return;
            }

            const fragment = document.createDocumentFragment();
            items.forEach((pet) => {
                const item = createElement("article", "dashboard-list-item");
                const species = pet.species.toLocaleLowerCase();
                const avatar = createElement(
                    "span",
                    "pet-avatar",
                    species === "cat" ? "🐱" : species === "dog" ? "🐶" : "🐾",
                );
                avatar.setAttribute("aria-hidden", "true");
                const copy = createElement("div", "list-item-copy");
                copy.append(createElement("h3", "", pet.name));
                const details = createElement("p");
                details.append(document.createTextNode(pet.species));
                if (pet.breed) {
                    details.append(
                        document.createTextNode(" · "),
                        document.createTextNode(pet.breed),
                    );
                }
                copy.append(details);
                const edit = createElement("a", "icon-link", "→");
                edit.href = pet.edit_url;
                edit.setAttribute("aria-label", `Edit ${pet.name}`);
                item.append(avatar, copy, edit);
                fragment.append(item);
            });
            petsList.replaceChildren(fragment);
        };

        const refreshDashboard = async () => {
            if (isRefreshing || document.visibilityState === "hidden") return;
            isRefreshing = true;
            try {
                const response = await fetch(dashboard.getAttribute("data-dashboard-refresh"), {
                    headers: { Accept: "application/json" },
                    cache: "no-store",
                    credentials: "same-origin",
                });
                if (!response.ok) {
                    throw new Error(`Dashboard refresh failed with status ${response.status}`);
                }
                const data = await response.json();
                if (
                    !Number.isInteger(data.pet_count)
                    || !Number.isInteger(data.upcoming_count)
                    || !Array.isArray(data.pets)
                    || !Array.isArray(data.appointments)
                ) {
                    throw new Error("Dashboard refresh returned invalid data");
                }
                if (petCount) petCount.textContent = String(data.pet_count);
                if (appointmentCount) appointmentCount.textContent = String(data.upcoming_count);
                renderPets(data.pets);
                renderAppointments(data.appointments);
                if (status) status.textContent = "Dashboard updated.";
            } catch (error) {
                console.error(error);
                if (status) status.textContent = "Dashboard could not refresh. Retrying shortly.";
            } finally {
                isRefreshing = false;
            }
        };

        refreshDashboard();
        window.setInterval(refreshDashboard, 30000);
    }

    const navToggle = document.querySelector(".nav-toggle");
    const nav = document.querySelector("#primary-nav");

    if (navToggle && nav) {
        navToggle.addEventListener("click", () => {
            const isExpanded = navToggle.getAttribute("aria-expanded") === "true";
            navToggle.setAttribute("aria-expanded", String(!isExpanded));
            nav.classList.toggle("is-open", !isExpanded);
        });

        nav.addEventListener("click", (event) => {
            if (event.target instanceof Element && event.target.closest("a, button")) {
                navToggle.setAttribute("aria-expanded", "false");
                nav.classList.remove("is-open");
            }
        });
    }

    document.querySelectorAll(".alert-dismiss").forEach((button) => {
        button.addEventListener("click", () => button.closest(".alert")?.remove());
    });

    document.querySelectorAll(".js-filter-table").forEach((toolbar) => {
        const search = toolbar.querySelector(".js-filter-search");
        const count = toolbar.querySelector(".js-result-count");
        const table = toolbar.parentElement?.querySelector(".table-wrap");
        const rows = Array.from(table?.querySelectorAll(".js-filter-row") ?? []);
        const empty = table?.querySelector(".js-filter-empty");
        const filterButtons = Array.from(toolbar.querySelectorAll("[data-appointment-filter]"));
        const itemLabel = toolbar.getAttribute("data-item-label") ?? "item";
        let appointmentFilter = "all";

        const updateResults = () => {
            const query = search instanceof HTMLInputElement
                ? search.value.trim().toLocaleLowerCase()
                : "";
            let visibleCount = 0;

            rows.forEach((row) => {
                const matchesSearch = (row.getAttribute("data-search") ?? "")
                    .toLocaleLowerCase()
                    .includes(query);
                const appointmentDate = row.getAttribute("data-appointment-date");
                const isUpcoming = appointmentDate
                    ? Date.parse(appointmentDate) >= Date.now()
                    : true;
                const matchesDate = appointmentFilter === "all"
                    || (appointmentFilter === "upcoming" && isUpcoming)
                    || (appointmentFilter === "past" && !isUpcoming);
                const isVisible = matchesSearch && matchesDate;

                row.hidden = !isVisible;
                if (isVisible) visibleCount += 1;
            });

            if (count) {
                count.textContent = `Showing ${visibleCount} of ${rows.length} ${itemLabel}${rows.length === 1 ? "" : "s"}`;
            }
            if (empty) empty.hidden = visibleCount > 0;
        };

        search?.addEventListener("input", updateResults);
        filterButtons.forEach((button) => {
            button.addEventListener("click", () => {
                appointmentFilter = button.getAttribute("data-appointment-filter") ?? "all";
                filterButtons.forEach((filterButton) => {
                    const isActive = filterButton === button;
                    filterButton.classList.toggle("is-active", isActive);
                    filterButton.setAttribute("aria-pressed", String(isActive));
                });
                updateResults();
            });
        });

        updateResults();
    });
});
