
document.addEventListener("DOMContentLoaded", () => {

    const dropdowns = document.querySelectorAll("[data-dropdown]");

    dropdowns.forEach(dropdown => {

        const toggle = dropdown.querySelector(".dropdown-toggle");
        const label = toggle.querySelector("span");
        const input = dropdown.querySelector('input[name="category"]');
        const options = dropdown.querySelectorAll("[data-value]");

        function updateSelection() {
            options.forEach(option => {
                const selected = option.dataset.value === input.value;

                option.classList.toggle("selected", selected);
                option.setAttribute(
                    "aria-selected",
                    selected ? "true" : "false"
                );
            });
        }

        updateSelection();

        toggle.addEventListener("click", () => {

            document.querySelectorAll("[data-dropdown]").forEach(item => {
                if (item !== dropdown) {
                    item.classList.remove("open");
                }
            });

            dropdown.classList.toggle("open");
        });

        options.forEach(option => {

            option.addEventListener("click", () => {

                input.value = option.dataset.value;
                label.textContent = option.dataset.value;

                updateSelection();
                dropdown.classList.remove("open");
            });

        });

    });

    document.addEventListener("click", event => {

        dropdowns.forEach(dropdown => {

            if (!dropdown.contains(event.target)) {
                dropdown.classList.remove("open");
            }

        });

    });

    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {
            dropdowns.forEach(dropdown => {
                dropdown.classList.remove("open");
            });
        }

    });

});
