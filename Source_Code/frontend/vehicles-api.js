/*
 * vehicles-api.js
 * ----------------
 * Fetches the vehicle catalogue from the Django backend and renders car
 * cards into #carsCollection.  Also populates the brand filter dropdown from
 * the real brand data returned by the API.
 *
 * After rendering, dispatches a "carsRendered" event so that script.js
 * (which owns the client-side filter logic) can re-attach its card list
 * and re-apply any active filters.
 */
document.addEventListener("DOMContentLoaded", async () => {
    const collection = document.getElementById("carsCollection");

    // Only run on the car listing page.
    if (!collection) return;

    const resultsCount = document.getElementById("resultsCount");
    const noResults = document.getElementById("noResults");
    const brandSelect = document.getElementById("brandFilter");

    try {
        const response = await fetch(
            "http://127.0.0.1:8001/api/vehicles/",
            {
                method: "GET",
                headers: { Accept: "application/json" },
                cache: "no-store"
            }
        );

        if (!response.ok) {
            throw new Error(`Vehicle request failed: ${response.status}`);
        }

        const result = await response.json();
        const vehicles = result.vehicles || [];

        // ---- Populate the brand filter dropdown from real data ----
        if (brandSelect) {
            const brands = [...new Set(vehicles.map(v => v.brand))].sort();
            // Preserve the "All Brands" option, replace the rest
            const current = brandSelect.value;
            brandSelect.innerHTML = '<option value="all">All Brands</option>';
            brands.forEach(b => {
                const opt = document.createElement("option");
                opt.value = b;
                opt.textContent = b;
                brandSelect.appendChild(opt);
            });
            if (current) brandSelect.value = current;
        }

        if (vehicles.length === 0) {
            collection.replaceChildren();
            if (resultsCount) resultsCount.textContent = "0";
            if (noResults) noResults.style.display = "block";
            return;
        }

        collection.replaceChildren();

        vehicles.forEach((vehicle) => {
            const card = document.createElement("article");
            card.className = "car-card";

            // Data attributes used by the client-side filter logic
            card.dataset.name = vehicle.name.toLowerCase();
            card.dataset.type = (vehicle.vehicle_type || "").toLowerCase();
            card.dataset.brand = (vehicle.brand || "").toLowerCase();
            card.dataset.price = vehicle.price_per_day;

            const imageContainer = document.createElement("div");
            imageContainer.className = "car-image";

            const image = document.createElement("img");
            image.alt = vehicle.name;
            image.loading = "lazy";

            if (vehicle.image_url) {
                image.src = vehicle.image_url;
            } else {
                imageContainer.classList.add("no-car-image");
                image.alt = `${vehicle.name} — image unavailable`;
            }

            imageContainer.appendChild(image);

            // Vehicle type tag (LUXURY, SUV, SPORTS, SEDAN)
            if (vehicle.vehicle_type) {
                const tag = document.createElement("span");
                tag.className = "car-tag";
                tag.textContent = vehicle.vehicle_type.toUpperCase();
                imageContainer.appendChild(tag);
            }

            const info = document.createElement("div");
            info.className = "car-info";

            const name = document.createElement("h3");
            name.textContent = vehicle.name;

            const specs = document.createElement("p");
            specs.className = "car-specs";
            const specParts = [vehicle.brand];
            if (vehicle.transmission) specParts.push(vehicle.transmission);
            if (vehicle.seats) specParts.push(`${vehicle.seats} Seats`);
            specs.innerHTML = specParts.join(' <span>&bull;</span> ');

            const bottom = document.createElement("div");
            bottom.className = "car-bottom";

            const price = document.createElement("strong");
            price.innerHTML =
                `&#8358;${Number(vehicle.price_per_day).toLocaleString("en-NG")} <span>/day</span>`;

            const details = document.createElement("a");
            details.href = `car-details.html?vehicleId=${encodeURIComponent(vehicle.id)}`;
            details.textContent = "View Details \u2192";

            bottom.append(price, details);
            info.append(name, specs, bottom);
            card.append(imageContainer, info);
            collection.appendChild(card);
        });

        if (resultsCount) {
            resultsCount.textContent = String(vehicles.length);
        }

        if (noResults) noResults.style.display = "none";

        // Let script.js know the cards have been re-rendered so it can
        // refresh its card list reference and re-apply active filters.
        document.dispatchEvent(new CustomEvent("carsRendered"));
    } catch (error) {
        console.error("Could not load vehicles from Django:", error);
        collection.innerHTML =
            "<p>Unable to load vehicles. Please try again later.</p>";
    }
});
