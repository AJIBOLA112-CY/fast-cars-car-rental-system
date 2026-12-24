/* =====================================================
   FAST CARS - admin-editable content loader

   Pages mark editable text with  data-content="<key>"  and contact
   details with  data-contact="address|phone|email|opening_hours".
   The values are edited by the admin in Django admin
   (Page content / Contact us details). If the API is offline or a key has
   no value, the text already written in the HTML is simply left in place.
   ===================================================== */
(function () {
    const API = "http://127.0.0.1:8001/api/accounts";

    async function getJson(path) {
        const response = await fetch(API + path);
        if (!response.ok) throw new Error("Request failed: " + response.status);
        return response.json();
    }

    // Replace the text of every element that has a data-content key.
    async function loadPageContent() {
        const targets = document.querySelectorAll("[data-content]");
        if (!targets.length) return;
        const data = await getJson("/site-content/");
        targets.forEach(function (element) {
            const page = (data.pages || {})[element.dataset.content];
            // textContent (not innerHTML) so admin text can never inject HTML.
            if (page && page.content) element.textContent = page.content;
        });
    }

    // Fill the contact details block and reveal it when something exists.
    async function loadContactDetails() {
        const targets = document.querySelectorAll("[data-contact]");
        if (!targets.length) return;
        const data = await getJson("/contact-info/");
        const info = data.contact || {};
        let shown = 0;
        targets.forEach(function (element) {
            const value = info[element.dataset.contact];
            const row = element.closest("[data-contact-row]") || element;
            if (value) {
                element.textContent = value;
                row.hidden = false;
                shown += 1;
            } else {
                row.hidden = true;
            }
        });
        const box = document.getElementById("contactDetails");
        if (box) box.hidden = shown === 0;
    }

    document.addEventListener("DOMContentLoaded", function () {
        loadPageContent().catch(function (e) { console.warn("Page content not loaded:", e); });
        loadContactDetails().catch(function (e) { console.warn("Contact details not loaded:", e); });
    });
})();
