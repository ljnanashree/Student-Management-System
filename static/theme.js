
document.addEventListener("DOMContentLoaded", function () {
    const themeToggle = document.getElementById("themeToggle");

    let savedTheme = localStorage.getItem("studentHubTheme") || "dark";

    function applyTheme() {
        document.documentElement.setAttribute("data-theme", savedTheme);

        if (themeToggle) {
            themeToggle.textContent =
                savedTheme === "dark" ? "🌙 Dark Mode" : "☀️ Light Mode";
        }

        // Notify Chart.js that the theme has changed
        document.dispatchEvent(
            new CustomEvent("studentHubThemeChanged", {
                detail: { theme: savedTheme }
            })
        );
    }

    applyTheme();

    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            savedTheme = savedTheme === "dark" ? "light" : "dark";

            localStorage.setItem("studentHubTheme", savedTheme);

            applyTheme();
        });
    }
});
