/* =====================================================

   FASTCARS - HERO SLIDESHOW

   ===================================================== */



const slides = document.querySelectorAll(".hero-slide");

const dots = document.querySelectorAll(".dot");



let currentSlide = 0;



function showSlide(index) {



    if (!slides.length) return;



    slides.forEach((slide) => {

        slide.classList.remove("active");

    });



    dots.forEach((dot) => {

        dot.classList.remove("active");

    });



    slides[index].classList.add("active");



    if (dots[index]) {

        dots[index].classList.add("active");

    }



    currentSlide = index;

}





/* Hero slider dots */



dots.forEach((dot, index) => {



    dot.addEventListener("click", () => {

        showSlide(index);

    });



});





/* Automatic slideshow */



if (slides.length > 1) {



    setInterval(() => {



        currentSlide++;



        if (currentSlide >= slides.length) {

            currentSlide = 0;

        }



        showSlide(currentSlide);



    }, 5000);



}





/* =====================================================

   FASTCARS - ALL VEHICLE DETAILS

   ===================================================== */



const vehicleData = {



    /* ================= HOME CARS ================= */



    sedan: {

        name: "Premium Sedan",

        image: "images/car1.jpg",

        description: "Experience a smooth, comfortable and reliable driving experience with our premium sedan.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "Sedan",

        price: "₦50,000"

    },



    suv: {

        name: "Luxury SUV",

        image: "images/car2.jpg",

        description: "Enjoy extra space, comfort and confidence with our premium luxury SUV.",

        transmission: "Automatic",

        seats: "7 Seats",

        fuel: "Petrol",

        type: "SUV",

        price: "₦75,000"

    },



    sports: {

        name: "Sports Car",

        image: "images/car3.jpg",

        description: "Enjoy a powerful and exciting driving experience with our premium sports car.",

        transmission: "Automatic",

        seats: "2 Seats",

        fuel: "Petrol",

        type: "Sports",

        price: "₦100,000"

    },





    /* ================= SEE ALL CARS ================= */



    sclass: {

        name: "Mercedes-Benz S-Class",

        image: "images/car5.jpg",

        description: "Travel in luxury and comfort with the Mercedes-Benz S-Class, designed for a premium driving experience.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "Luxury Sedan",

        price: "₦150,000"

    },



    "range-rover": {

        name: "Range Rover Sport",

        image: "images/car6.jpg",

        description: "Experience premium comfort, powerful performance and confident handling with the Range Rover Sport.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "SUV",

        price: "₦180,000"

    },



    "bmw-m4": {

        name: "BMW M4",

        image: "images/car7.jpg",

        description: "Enjoy a dynamic and exciting driving experience with the powerful BMW M4.",

        transmission: "Automatic",

        seats: "4 Seats",

        fuel: "Petrol",

        type: "Sports",

        price: "₦140,000"

    },



    prado: {

        name: "Toyota Prado",

        image: "images/car8.jpg",

        description: "A spacious and dependable SUV built for comfortable city driving and longer journeys.",

        transmission: "Automatic",

        seats: "7 Seats",

        fuel: "Petrol",

        type: "SUV",

        price: "₦120,000"

    },



    "lexus-lx": {

        name: "Lexus LX 600",

        image: "images/car9.jpg",

        description: "Experience refined luxury, spacious seating and premium comfort with the Lexus LX 600.",

        transmission: "Automatic",

        seats: "7 Seats",

        fuel: "Petrol",

        type: "Luxury SUV",

        price: "₦200,000"

    },



    gle: {

        name: "Mercedes-Benz GLE",

        image: "images/car10.jpg",

        description: "Enjoy a premium combination of comfort, technology and SUV capability with the Mercedes-Benz GLE.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "SUV",

        price: "₦130,000"

    },



    camry: {

        name: "Toyota Camry",

        image: "images/car11.jpg",

        description: "A comfortable and reliable sedan suitable for everyday trips, business travel and city driving.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "Sedan",

        price: "₦70,000"

    },



    "bmw-x5": {

        name: "BMW X5",

        image: "images/car12.jpg",

        description: "Combine luxury, space and performance with the premium BMW X5 SUV.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "SUV",

        price: "₦145,000"

    },



    porsche: {

        name: "Porsche 911",

        image: "images/car13.jpg",

        description: "Enjoy an unforgettable sports-car experience with the iconic Porsche 911.",

        transmission: "Automatic",

        seats: "2 Seats",

        fuel: "Petrol",

        type: "Sports",

        price: "₦220,000"

    },



    gclass: {

        name: "Mercedes-Benz G-Class",

        image: "images/car14.jpg",

        description: "Experience bold design, luxury and commanding road presence with the Mercedes-Benz G-Class.",

        transmission: "Automatic",

        seats: "5 Seats",

        fuel: "Petrol",

        type: "Luxury SUV",

        price: "₦250,000"

    }



};





/* =====================================================

   GET SELECTED VEHICLE FROM URL

   ===================================================== */



const urlParams = new URLSearchParams(window.location.search);



const selectedCar = urlParams.get("car");





/* =====================================================

   UPDATE VEHICLE DETAILS PAGE

   ===================================================== */



if (

    selectedCar &&

    vehicleData[selectedCar] &&

    document.getElementById("vehicleName")

) {



    const car = vehicleData[selectedCar];





    document.getElementById("vehicleName").textContent =

        car.name;





    document.getElementById("vehicleImage").src =

        car.image;





    document.getElementById("vehicleImage").alt =

        car.name;





    document.getElementById("vehicleDescription").textContent =

        car.description;





    document.getElementById("vehicleTransmission").textContent =

        car.transmission;





    document.getElementById("vehicleSeats").textContent =

        car.seats;





    document.getElementById("vehicleFuel").textContent =

        car.fuel;





    document.getElementById("vehicleType").textContent =

        car.type;





    document.getElementById("vehiclePrice").textContent =

        car.price;



}

/* =====================================================

   FASTCARS - CAR SEARCH & FILTER

   ===================================================== */



const carSearch = document.getElementById("carSearch");

const filterButtons = document.querySelectorAll(".filter-btn");

const minPrice = document.getElementById("minPrice");

const maxPrice = document.getElementById("maxPrice");

const priceValue = document.getElementById("priceValue");

const filterSearchBtn = document.getElementById("filterSearchBtn");

const clearFilters = document.getElementById("clearFilters");

const brandFilter = document.getElementById("brandFilter");

// carCards is refreshed whenever vehicles-api.js re-renders the list
// (e.g. after fetching from the API) so newly added cars are included.
let carCards = document.querySelectorAll("#carsCollection .car-card");

function refreshCards() {
    carCards = document.querySelectorAll("#carsCollection .car-card");
    if (carCards.length) {
        updatePriceDisplay();
        filterCars();
    }
}

// vehicles-api.js dispatches this event after replacing the card HTML
document.addEventListener("carsRendered", refreshCards);



const resultsCount = document.getElementById("resultsCount");

const noResults = document.getElementById("noResults");



let selectedType = "all";





/* Update price display */



function updatePriceDisplay() {



    let minimum = Number(minPrice.value);

    let maximum = Number(maxPrice.value);



    if (minimum > maximum) {

        minimum = maximum;

        minPrice.value = minimum;

    }



    priceValue.textContent =

        `₦${minimum.toLocaleString()} - ₦${maximum.toLocaleString()}`;

}





/* Filter cars */



function filterCars() {



    if (!carCards.length) return;



    const searchText =

        carSearch.value.toLowerCase().trim();



    const minimum =

        Number(minPrice.value);



    const maximum =

        Number(maxPrice.value);



    const selectedBrand =

        brandFilter ? brandFilter.value.toLowerCase() : "all";



    let visibleCars = 0;





    carCards.forEach((card) => {



        const carName =

            card.dataset.name.toLowerCase();



        const carBrand =

            (card.dataset.brand || "").toLowerCase();



        const carType =

            card.dataset.type;



        const carPrice =

            Number(card.dataset.price);





        const matchesSearch =

            carName.includes(searchText) ||

            carBrand.includes(searchText);



        const matchesType =

            selectedType === "all" ||

            carType === selectedType;



        const matchesBrand =

            selectedBrand === "all" ||

            carBrand === selectedBrand;



        const matchesPrice =

            carPrice >= minimum &&

            carPrice <= maximum;





        if (

            matchesSearch &&

            matchesType &&

            matchesBrand &&

            matchesPrice

        ) {



            card.style.display = "";



            visibleCars++;



        } else {



            card.style.display = "none";



        }



    });





    resultsCount.textContent =

        visibleCars;





    if (visibleCars === 0) {



        noResults.style.display = "block";



    } else {



        noResults.style.display = "none";



    }



}





/* Vehicle type buttons */



filterButtons.forEach((button) => {



    button.addEventListener("click", () => {



        filterButtons.forEach((btn) => {

            btn.classList.remove("active");

        });



        button.classList.add("active");



        selectedType =

            button.dataset.type;



        filterCars();



    });



});





/* Search while typing */



if (carSearch) {



    carSearch.addEventListener(

        "input",

        filterCars

    );



}





/* Brand filter dropdown */



if (brandFilter) {



    brandFilter.addEventListener(

        "change",

        filterCars

    );



}





/* Price sliders */



if (minPrice) {



    minPrice.addEventListener(

        "input",

        updatePriceDisplay

    );



    minPrice.addEventListener(

        "change",

        filterCars

    );



}





if (maxPrice) {



    maxPrice.addEventListener(

        "input",

        updatePriceDisplay

    );



    maxPrice.addEventListener(

        "change",

        filterCars

    );



}





/* Search button */



if (filterSearchBtn) {



    filterSearchBtn.addEventListener(

        "click",

        filterCars

    );



}





/* Clear filters */



if (clearFilters) {



    clearFilters.addEventListener(

        "click",

        () => {



            carSearch.value = "";



            minPrice.value = 50000;



            maxPrice.value = 250000;



            selectedType = "all";



            if (brandFilter) brandFilter.value = "all";





            filterButtons.forEach((button) => {



                button.classList.remove("active");



            });





            filterButtons[0].classList.add("active");





            updatePriceDisplay();



            filterCars();



        }

    );



}





/* Initial setup */



if (carCards.length) {



    updatePriceDisplay();



    filterCars();



}

/* =========================================

   FAST CARS — BOOKING CALCULATOR

\========================================= */



const pickupDate = document.getElementById("pickupDate");

const returnDate = document.getElementById("returnDate");



const summaryVehicle = document.getElementById("summaryVehicle");

const summaryDailyPrice = document.getElementById("summaryDailyPrice");

const summaryDays = document.getElementById("summaryDays");

const summarySubtotal = document.getElementById("summarySubtotal");

const summaryServiceFee = document.getElementById("summaryServiceFee");

const summaryTotal = document.getElementById("summaryTotal");



const pickupLocation = document.getElementById("pickupLocation");

const returnLocation = document.getElementById("returnLocation");

const finalBookButton = document.getElementById("finalBookButton");





/* =========================================

   GET CURRENT VEHICLE

\========================================= */



const bookingParams = new URLSearchParams(window.location.search);

const bookingCar = bookingParams.get("car");






/* =========================================

   FIND VEHICLE FROM EXISTING DATA

\========================================= */



/* =========================================

   GET VEHICLE FROM CURRENT DETAILS PAGE

\========================================= */



let selectedBookingVehicle = null;

// Keep the existing ?car=sports-style vehicle selection working.
if (bookingCar && vehicleData[bookingCar]) {
    const car = vehicleData[bookingCar];
    const parsedPrice = Number(
        String(car.price).replace(/[^0-9.]/g, "")
    );

    if (parsedPrice > 0) {
        selectedBookingVehicle = {
            name: car.name,
            price: parsedPrice
        };
    }
}
// Read the vehicle ID used by Django-backed car details pages.
const bookingVehicleId = bookingParams.get("vehicleId");

if (bookingVehicleId) {
    fetch("http://127.0.0.1:8001/api/vehicles/")
        .then(response => {
            if (!response.ok) {
                throw new Error(`Vehicle request failed: ${response.status}`);
            }
            return response.json();
        })
        .then(result => {
            const vehicle = (result.vehicles || []).find(
                item => String(item.id) === bookingVehicleId
            );

            if (!vehicle) {
                throw new Error("Selected vehicle was not found.");
            }

            const price = Number(vehicle.price_per_day);

            if (!Number.isFinite(price) || price <= 0) {
                throw new Error("Selected vehicle has an invalid price.");
            }

            selectedBookingVehicle = {
                id: vehicle.id,
                name: vehicle.name,
                price: price
            };

            // Update the rental summary with the actual Django vehicle.
            if (summaryVehicle) {
                summaryVehicle.textContent = vehicle.name;
            }

            if (summaryDailyPrice) {
                summaryDailyPrice.textContent =
                    "₦" + price.toLocaleString("en-NG");
            }

            // Refresh the calculator after the vehicle price is loaded.
            calculateBooking();
        })
        .catch(error => {
            console.error("Could not load booking vehicle:", error);
        });
}

// Fallback for pages that display a vehicle name and price directly.
if (
    !selectedBookingVehicle &&
    typeof displayedVehicleName !== "undefined" &&
    typeof displayedVehiclePrice !== "undefined" &&
    displayedVehicleName &&
    displayedVehiclePrice
) {
    const vehicleName = displayedVehicleName.textContent.trim();
    const vehiclePrice = Number(
        displayedVehiclePrice.textContent.replace(/[^0-9.]/g, "")
    );

    if (vehicleName && vehiclePrice > 0) {
        selectedBookingVehicle = {
            name: vehicleName,
            price: vehiclePrice
        };
    }
}

/* =========================================

   DISPLAY SELECTED VEHICLE

\========================================= */



if (selectedBookingVehicle && summaryVehicle && summaryDailyPrice) {



    summaryVehicle.textContent = selectedBookingVehicle.name;



    summaryDailyPrice.textContent =

        "₦" + selectedBookingVehicle.price.toLocaleString();



}





/* =========================================

   CALCULATE RENTAL

\========================================= */




function calculateBooking() {
    if (!pickupDate || !returnDate) return;

    if (!pickupDate.value || !returnDate.value) {
        summaryDays.textContent = "0 Days";
        summarySubtotal.textContent = "₦0";
        summaryServiceFee.textContent = "₦0";
        summaryTotal.textContent = "₦0";
        return;
    }

    // Read the selected vehicle's price.
    const dailyPrice = Number(selectedBookingVehicle?.price);

    if (!Number.isFinite(dailyPrice) || dailyPrice <= 0) {
        console.error("Selected vehicle price is missing or invalid.");
        return;
    }

    // Parse the date values using local calendar dates.
    const [startYear, startMonth, startDay] =
        pickupDate.value.split("-").map(Number);

    const [endYear, endMonth, endDay] =
        returnDate.value.split("-").map(Number);

    const startDate = new Date(startYear, startMonth - 1, startDay);
    const endDate = new Date(endYear, endMonth - 1, endDay);

    const days = Math.round(
        (endDate - startDate) / (1000 * 60 * 60 * 24)
    );

    if (days <= 0) {
        summaryDays.textContent = "Invalid dates";
        summarySubtotal.textContent = "₦0";
        summaryServiceFee.textContent = "₦0";
        summaryTotal.textContent = "₦0";
        return;
    }

    const subtotal = dailyPrice * days;
    const serviceFee = subtotal * 0.05;
    const total = subtotal + serviceFee;

    summaryDays.textContent = `${days} ${days === 1 ? "Day" : "Days"}`;
    summarySubtotal.textContent = `₦${subtotal.toLocaleString("en-NG")}`;
    summaryServiceFee.textContent = `₦${serviceFee.toLocaleString("en-NG")}`;
    summaryTotal.textContent = `₦${total.toLocaleString("en-NG")}`;
}



/* =========================================

   DATE EVENTS

\========================================= */



if (pickupDate) {

    pickupDate.addEventListener(

        "change",

        calculateBooking

    );

}



if (returnDate) {

    returnDate.addEventListener(

        "change",

        calculateBooking

    );

}



/* =========================================

   BOOKING VALIDATION

\========================================= */





function validateBooking() {



    if (!selectedBookingVehicle) {

        showBookingAlert(

            "Vehicle unavailable",

            "Please return to the vehicle page and select a vehicle."

        );

        return false;

    }



    if (!pickupLocation.value) {

        showBookingAlert(

            "Pickup location required",

            "Please select your pickup location."

        );

        pickupLocation.focus();

        return false;

    }



    if (!returnLocation.value) {

        showBookingAlert(

            "Return location required",

            "Please select your return location."

        );

        returnLocation.focus();

        return false;

    }



    if (!pickupDate.value) {

        showBookingAlert(

            "Pickup date required",

            "Please select your pickup date."

        );

        pickupDate.focus();

        return false;

    }



    if (!returnDate.value) {

        showBookingAlert(

            "Return date required",

            "Please select your return date."

        );

        returnDate.focus();

        return false;

    }



    const startDate = new Date(pickupDate.value);

    const endDate = new Date(returnDate.value);



    if (endDate <= startDate) {

        showBookingAlert(

            "Invalid booking dates",

            "Your return date must be after your pickup date."

        );

        returnDate.focus();

        return false;

    }



    return true;

}





/* =========================================

   BOOK NOW BUTTON

\========================================= */



if (finalBookButton) {

    finalBookButton.addEventListener(

        "click",

        function () {



            /* STOP IF SOMETHING IS MISSING */



            if (!validateBooking()) {

                return;

            }





            /* CALCULATE FINAL BOOKING */



            const startDate =

                new Date(pickupDate.value);



            const endDate =

                new Date(returnDate.value);





            const days =

                Math.ceil(

                    (endDate - startDate) /

                    (1000 * 60 * 60 * 24)

                );





            const subtotal =

                selectedBookingVehicle.price * days;





            const serviceFee =

                subtotal * 0.05;





            const total =

                subtotal + serviceFee;





            /* SHOW SUCCESS */



            showBookingAlert(

                "Booking details ready",

                "Your " +

                selectedBookingVehicle.name +

                " booking for " +

                days +

                (days === 1 ? " day" : " days") +

                " has been validated. Total: ₦" +

                total.toLocaleString() +

                "."

            );



        }

    );



}



/* =========================================

   INITIAL CALCULATION

\========================================= */



calculateBooking();



/* =========================================

   CUSTOMER DETAILS + CONFIRMATION

\========================================= */




const confirmBookingButton =
    document.getElementById("confirmBookingButton");

async function fastCarsLoadBookingCustomer() {
    const response = await fetch(
        `${FAST_CARS_API}/accounts/me/`,
        {
            method: "GET",
            credentials: "include",
            headers: {
                "Accept": "application/json"
            }
        }
    );

    if (response.status === 401) {
        return null;
    }

    if (!response.ok) {
        throw new Error("Could not load your account details.");
    }

    return await response.json();
}




const customerName =

    document.getElementById("customerName");



const customerEmail =

    document.getElementById("customerEmail");



const customerPhone =

    document.getElementById("customerPhone");



const customerLicense =

    document.getElementById("customerLicense");



const customerMessage =

    document.getElementById("customerMessage");

// Prefill booking identity from Django's authenticated session when available.
async function fastCarsAutofillBookingCustomer() {
    if (!customerName || !customerEmail || !customerPhone) return;
    try {
        const account = await fastCarsLoadBookingCustomer();
        if (!account) return;
        customerName.value = account.full_name || "";
        customerEmail.value = account.email || "";
        customerPhone.value = account.phone || "";
        [customerName, customerEmail, customerPhone].forEach((field) => {
            field.readOnly = true;
            field.setAttribute("aria-readonly", "true");
        });
    } catch (error) {
        console.error("Could not autofill booking details:", error);
    }
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", fastCarsAutofillBookingCustomer);
} else {
    fastCarsAutofillBookingCustomer();
}







if (confirmBookingButton) {

    confirmBookingButton.addEventListener("click", async function () {

        
let name = customerName.value.trim();
let email = customerEmail.value.trim();
let phone = customerPhone.value.trim();

const license = customerLicense.value.trim();

try {
    const account = await fastCarsLoadBookingCustomer();

    if (!account) {
        // Not logged in — redirect to login and come back after.
        const returnTo = window.location.pathname.split("/").pop() + window.location.search;
        sessionStorage.setItem("fastCarsReturnTo", returnTo);
        showBookingAlert("Please log in", "You need to be logged in to book a car. Redirecting to login...");
        setTimeout(function () { window.location.href = "login.html"; }, 1500);
        return;
    }

    name = account.full_name || name;
    email = account.email || email;
    phone = account.phone || phone;

    customerName.value = name;
    customerEmail.value = email;
    customerPhone.value = phone;
} catch (error) {
    console.error("Could not load booking customer:", error);

    showBookingAlert(
        "Account details unavailable",
        "We couldn't load your account details. Please try again."
    );

    return;
}




        if (!name || !email || !phone) {

            showBookingAlert(

                "Missing details",

                "Please complete your name, email and phone number."

            );

            return;

        }



        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;



        if (!emailPattern.test(email)) {

            showBookingAlert(

                "Invalid email",

                "Please enter a valid email address."

            );

            customerEmail.focus();

            return;

        }



        if (!selectedBookingVehicle) {

            showBookingAlert(

                "Vehicle unavailable",

                "Please return to the vehicle page and select a car."

            );

            return;

        }



        if (

            !pickupLocation.value ||

            !returnLocation.value ||

            !pickupDate.value ||

            !returnDate.value

        ) {

            showBookingAlert(

                "Booking details missing",

                "Please complete your pickup, return and date selections."

            );

            return;

        }



        const startDate = new Date(pickupDate.value);

        const endDate = new Date(returnDate.value);



        if (endDate <= startDate) {

            showBookingAlert(

                "Invalid dates",

                "Your return date must be after your pickup date."

            );

            return;

        }



        const days = Math.ceil(

            (endDate - startDate) / (1000 * 60 * 60 * 24)

        );

        const subtotal = selectedBookingVehicle.price * days;

        const serviceFee = subtotal * 0.05;

        const total = subtotal + serviceFee;



        const bookingData = {

            vehicle: selectedBookingVehicle.name,

            vehiclePrice: selectedBookingVehicle.price,

            customerName: name,

            customerEmail: email,

            customerPhone: phone,

            customerLicense: license,

            customerMessage: customerMessage

                ? customerMessage.value.trim()

                : "",

            pickupLocation: pickupLocation.value,

            returnLocation: returnLocation.value,

            pickupDate: pickupDate.value,

            returnDate: returnDate.value,

            days,

            subtotal,

            serviceFee,

            total

        };



        try {

            const csrfResponse = await fetch(

                "http://127.0.0.1:8001/api/accounts/csrf/",

                { credentials: "include" }

            );



            if (!csrfResponse.ok) {

                throw new Error("Could not obtain the security token.");

            }



            const csrfData = await csrfResponse.json();



            const bookingResponse = await fetch(

                "http://127.0.0.1:8001/api/bookings/",

                {

                    method: "POST",

                    credentials: "include",

                    headers: {

                        "Content-Type": "application/json",

                        "X-CSRFToken": csrfData.csrfToken

                    },

                    body: JSON.stringify({

                        vehicle: bookingData.vehicle,
                        vehicle_id: selectedBookingVehicle.id,
                        // NOTE: the server ignores the price fields below and recalculates them from the database.

                        vehicle_price: bookingData.vehiclePrice,

                        customer_name: bookingData.customerName,

                        customer_phone: bookingData.customerPhone,

                        pickup_location: bookingData.pickupLocation,

                        return_location: bookingData.returnLocation,

                        pickup_date: bookingData.pickupDate,

                        return_date: bookingData.returnDate,

                        rental_days: bookingData.days,

                        subtotal: bookingData.subtotal,

                        service_fee: bookingData.serviceFee,

                        total_price: bookingData.total

                    })

                }

            );



            const result = await bookingResponse.json();



            if (!bookingResponse.ok) {

                throw new Error(

                    result.error ||

                    result.message ||

                    "Django rejected the booking."

                );

            }




bookingData.bookingReference =
    result.booking?.reference ||
    result.booking?.booking_reference ||
    result.bookingReference ||
    result.booking_reference ||
    result.reference;

// Use the details returned by the backend when available.
if (result.booking) {
    // The server is the source of truth for the rental length and prices.
    bookingData.days = result.booking.rental_days ?? bookingData.days;
    bookingData.vehiclePrice = Number(result.booking.vehicle_price ?? bookingData.vehiclePrice);
    bookingData.subtotal = Number(result.booking.subtotal ?? bookingData.subtotal);
    bookingData.serviceFee = Number(result.booking.service_fee ?? bookingData.serviceFee);
    bookingData.total = Number(result.booking.total_price ?? bookingData.total);

    bookingData.customerName =
        result.booking.customer_name || bookingData.customerName;

    bookingData.customerEmail =
        result.booking.customer_email || bookingData.customerEmail;

    bookingData.customerPhone =
        result.booking.customer_phone || bookingData.customerPhone;
}

sessionStorage.setItem(
    "fastCarsBooking",
    JSON.stringify(bookingData)
);

// Go straight to the dashboard so the new booking appears immediately.
sessionStorage.setItem("fastCarsBookingSuccess", "1");
window.location.href = "dashboard.html";


        } catch (error) {

            console.error("Booking submission failed:", error);



            showBookingAlert(

                "Booking not saved",

                error.message || "Please try again."

            );

        }

    });

}



            /* =========================================

   CUSTOM ALERT SYSTEM

\========================================= */



const customAlert =

    document.getElementById("customAlert");



const alertTitle =

    document.getElementById("alertTitle");



const alertMessage =

    document.getElementById("alertMessage");



const alertClose =

    document.getElementById("alertClose");





function showBookingAlert(title, message) {



    if (!customAlert) {

        console.error("FAST CARS alert element not found.");

        return;

    }



    if (alertTitle) {

        alertTitle.textContent = title;

    }



    if (alertMessage) {

        alertMessage.textContent = message;

    }



    customAlert.classList.add("active");

}





function closeBookingAlert() {



    if (!customAlert) {

        return;

    }



    customAlert.classList.remove("active");

}





/* Close button */



if (alertClose) {



    alertClose.addEventListener(

        "click",

        closeBookingAlert

    );



}





/* Click outside alert */



if (customAlert) {



    customAlert.addEventListener(

        "click",

        function (event) {



            if (event.target === customAlert) {



                closeBookingAlert();



            }



        }

    );



}

/* =========================================

   LIVE BOOKING PREVIEW

\========================================= */



function updateBookingPreview() {



    /* VEHICLE */



    const previewVehicle =

        document.getElementById("confirmationVehicle");



    if (previewVehicle && selectedBookingVehicle) {



        previewVehicle.textContent =

            selectedBookingVehicle.name;



    }





    /* PICKUP */



    const previewPickup =

        document.getElementById("confirmationPickup");



    if (previewPickup) {



        previewPickup.textContent =

            pickupLocation && pickupLocation.value

                ? pickupLocation.value

                : "—";



    }





    /* RETURN */



    const previewReturn =

        document.getElementById("confirmationReturn");



    if (previewReturn) {



        previewReturn.textContent =

            returnLocation && returnLocation.value

                ? returnLocation.value

                : "—";



    }





    /* DATES */



    const previewDays =

        document.getElementById("confirmationDays");



    const previewTotal =

        document.getElementById("confirmationTotal");





    if (

        pickupDate &&

        returnDate &&

        pickupDate.value &&

        returnDate.value

    ) {



        const startDate =

            new Date(pickupDate.value);



        const endDate =

            new Date(returnDate.value);





        if (endDate > startDate) {



            const days =

                Math.ceil(

                    (endDate - startDate) /

                    (1000 * 60 * 60 * 24)

                );





            const subtotal =

                selectedBookingVehicle

                    ? selectedBookingVehicle.price * days

                    : 0;





            const serviceFee =

                subtotal * 0.05;





            const total =

                subtotal + serviceFee;





            if (previewDays) {



                previewDays.textContent =

                    days +

                    (days === 1 ? " Day" : " Days");



            }





            if (previewTotal) {



                previewTotal.textContent =

                    "₦" +

                    total.toLocaleString();



            }



        }



        else {



            if (previewDays) {



                previewDays.textContent =

                    "0 Days";



            }





            if (previewTotal) {



                previewTotal.textContent =

                    "₦0";



            }



        }



    }



    else {



        if (previewDays) {



            previewDays.textContent =

                "0 Days";



        }





        if (previewTotal) {



            previewTotal.textContent =

                "₦0";



        }



    }



}





/* UPDATE WHEN BOOKING DETAILS CHANGE */



if (pickupLocation) {



    pickupLocation.addEventListener(

        "change",

        updateBookingPreview

    );



}





if (returnLocation) {



    returnLocation.addEventListener(

        "change",

        updateBookingPreview

    );



}





if (pickupDate) {



    pickupDate.addEventListener(

        "change",

        updateBookingPreview

    );



}





if (returnDate) {



    returnDate.addEventListener(

        "change",

        updateBookingPreview

    );



}





/* INITIAL PREVIEW */



updateBookingPreview();

/* =========================================

   MOBILE NAVIGATION

\========================================= */



const mobileMenuBtn =

    document.getElementById("mobileMenuBtn");



const mobileNav =

    document.getElementById("mobileNav");





if (mobileMenuBtn && mobileNav) {



    mobileMenuBtn.addEventListener(

        "click",

        function () {



            mobileNav.classList.toggle(

                "mobile-open"

            );



        }

    );





    const mobileLinks =

        mobileNav.querySelectorAll("a");





    mobileLinks.forEach(function (link) {



        link.addEventListener(

            "click",

            function () {



                mobileNav.classList.remove(

                    "mobile-open"

                );



            }

        );



    });



}

/* =========================================
   FAST CARS AUTHENTICATION (DJANGO SESSION)
   Login and registration now use Django as the source of truth.
========================================= */

const FAST_CARS_API = "http://127.0.0.1:8001/api";

async function fastCarsGetCsrfToken() {
    const response = await fetch(`${FAST_CARS_API}/accounts/csrf/`, {
        method: "GET",
        credentials: "include",
        headers: { "Accept": "application/json" }
    });
    if (!response.ok) {
        throw new Error("Could not obtain the security token. Check that the Django server is running and CORS is configured for the frontend.");
    }
    const data = await response.json();
    if (!data.csrfToken) throw new Error("Django did not return a security token.");
    return data.csrfToken;
}

async function fastCarsPostAuth(path, payload) {
    const csrfToken = await fastCarsGetCsrfToken();
    const response = await fetch(`${FAST_CARS_API}${path}`, {
        method: "POST",
        credentials: "include",
        headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-CSRFToken": csrfToken
        },
        body: JSON.stringify(payload)
    });
    let data = {};
    try { data = await response.json(); } catch (_) { /* handled below */ }
    if (!response.ok) {
        throw new Error(data.error || data.message || `Request failed (${response.status}).`);
    }
    return data;
}

function fastCarsSaveSessionUser(user) {
    // Keep the existing dashboard UI working, but never store the password.
    const safeUser = {
        full_name: user.full_name || "",
        email: (user.email || "").toLowerCase(),
        phone: user.phone || ""
    };
    localStorage.setItem("fastCarsLoggedIn", "true");
    localStorage.setItem("fastCarsCurrentUser", JSON.stringify(safeUser));
    // Remove legacy single-user credentials; Django now validates credentials.
    localStorage.removeItem("fastCarsUser");
}

const loginForm = document.getElementById("loginForm");
if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const emailInput = document.getElementById("loginEmail");
        const passwordInput = document.getElementById("loginPassword");
        const email = emailInput ? emailInput.value.trim().toLowerCase() : "";
        const password = passwordInput ? passwordInput.value : "";

        if (!email) return showBookingAlert("Email required", "Please enter your email address.");
        if (!password) return showBookingAlert("Password required", "Please enter your password.");
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            return showBookingAlert("Invalid email address", "Please enter a valid email address.");
        }

        const submitButton = loginForm.querySelector('[type="submit"]');
        if (submitButton) submitButton.disabled = true;
        try {
            const result = await fastCarsPostAuth("/accounts/login/", { email, password });
            fastCarsSaveSessionUser(result.user || { email });
            window.location.href = "dashboard.html";
        } catch (error) {
            console.error("FAST CARS login failed:", error);
            showBookingAlert("Login failed", error.message || "Please check your details and try again.");
        } finally {
            if (submitButton) submitButton.disabled = false;
        }
    });
}

const registerForm = document.getElementById("registerForm");
if (registerForm) {
    registerForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const nameInput = document.getElementById("registerName");
        const emailInput = document.getElementById("registerEmail");
        const phoneInput = document.getElementById("registerPhone");
        const passwordInput = document.getElementById("registerPassword");
        const confirmInput = document.getElementById("registerConfirmPassword");
        const name = nameInput ? nameInput.value.trim() : "";
        const email = emailInput ? emailInput.value.trim().toLowerCase() : "";
        const phone = phoneInput ? phoneInput.value.trim() : "";
        const password = passwordInput ? passwordInput.value : "";
        const confirmPassword = confirmInput ? confirmInput.value : "";

        if (!name) return showBookingAlert("Full name required", "Please enter your full name.");
        if (!email) return showBookingAlert("Email required", "Please enter your email address.");
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            return showBookingAlert("Invalid email address", "Please enter a valid email address.");
        }
        if (!phone) return showBookingAlert("Phone number required", "Please enter your phone number.");
        if (!password) return showBookingAlert("Password required", "Please create a password.");
        if (password.length < 8) return showBookingAlert("Password too short", "Your password must contain at least 8 characters.");
        if (!confirmPassword) return showBookingAlert("Confirm password required", "Please enter your password again.");
        if (password !== confirmPassword) return showBookingAlert("Passwords do not match", "The passwords you entered are different. Please try again.");

        const submitButton = registerForm.querySelector('[type="submit"]');
        if (submitButton) submitButton.disabled = true;
        try {
            await fastCarsPostAuth("/accounts/register/", {
                full_name: name,
                email,
                phone,
                password
            });
            // Registration intentionally does not log the user in; the Django view
            // returns a created account but does not create an authenticated session.
            showBookingAlert("Account created", "Your account was created successfully. Please log in with your new email and password.");
            window.setTimeout(() => { window.location.href = "login.html"; }, 900);
        } catch (error) {
            console.error("FAST CARS registration failed:", error);
            showBookingAlert("Registration failed", error.message || "Please check your details and try again.");
        } finally {
            if (submitButton) submitButton.disabled = false;
        }
    });
}


const carDetailsLogin = document.getElementById("carDetailsLogin");

async function fastCarsUpdateCarDetailsAuthButton() {
    if (!carDetailsLogin) return;
    // Keep car browsing simple: this control never logs a customer out.
    carDetailsLogin.textContent = "Login";
    carDetailsLogin.href = "login.html";
    carDetailsLogin.onclick = function (event) {
        event.preventDefault();
        const returnTo = window.location.pathname.split("/").pop() + window.location.search + window.location.hash;
        sessionStorage.setItem("fastCarsReturnTo", returnTo);
        window.location.href = "login.html";
    };
    try {
        const response = await fetch(`${FAST_CARS_API}/accounts/me/`, { credentials: "include" });
        if (response.ok) {
            carDetailsLogin.textContent = "My Account";
            carDetailsLogin.href = "dashboard.html";
            carDetailsLogin.onclick = null;
        }
    } catch (error) {
        console.warn("Account status could not be checked; car browsing remains available.", error);
    }
}
fastCarsUpdateCarDetailsAuthButton();

/* FAST CARS: Load approved testimonials */
document.addEventListener("DOMContentLoaded", async function () {
    const grid = document.getElementById("testimonialGrid");

    if (!grid) return;

    try {
        const response = await fetch(
            "http://127.0.0.1:8001/api/accounts/testimonials/"
        );

        if (!response.ok) {
            throw new Error("Unable to load testimonials");
        }

        const data = await response.json();
        const testimonials = data.testimonials || [];

        if (testimonials.length === 0) {
            grid.innerHTML =
                "<p>No customer feedback has been published yet.</p>";
            return;
        }

        grid.replaceChildren();

        testimonials.forEach(function (item) {
            const card = document.createElement("article");
            card.className = "testimonial-card";

            const message = document.createElement("p");
            message.className = "testimonial-message";
            message.textContent = item.message;

            const customer = document.createElement("h3");
            customer.className = "testimonial-customer";
            customer.textContent = item.customer;

            card.append(message, customer);
            grid.appendChild(card);
        });
    } catch (error) {
        grid.replaceChildren();

        const notice = document.createElement("p");
        notice.textContent =
            "Customer feedback is temporarily unavailable.";

        grid.appendChild(notice);
        console.error("Testimonials error:", error);
    }
});

/* =========================================
   FAST CARS — TESTIMONIAL SUBMISSION
========================================= */
document.addEventListener("DOMContentLoaded", async function () {
    const form = document.getElementById("testimonialForm");
    const messageInput = document.getElementById("testimonialMessage");
    const charCount = document.getElementById("testimonialCharCount");
    const status = document.getElementById("testimonialFormStatus");
    const submitButton = document.getElementById("testimonialSubmit");
    const loginLink = document.getElementById("testimonialLoginLink");
    const action = document.getElementById("testimonialAction");

    // This script is shared by several pages.
    if (!form || !messageInput || !status) return;

    function showStatus(message, success = false) {
        status.textContent = message;
        status.style.color = success ? "#d7ff00" : "#ff7777";
    }

    // Keep the character counter updated.
    if (charCount) {
        messageInput.addEventListener("input", function () {
            charCount.textContent =
                `${messageInput.value.length} / 1000 characters`;
        });
    }

    // Check whether Django recognizes the visitor's session.
    try {
        const response = await fetch(
            `${FAST_CARS_API}/accounts/me/`,
            {
                method: "GET",
                credentials: "include",
                headers: { "Accept": "application/json" }
            }
        );

        if (response.ok) {
            if (loginLink) loginLink.hidden = true;
            if (action) action.hidden = true;
            form.hidden = false;
        } else if (response.status === 401) {
            form.hidden = true;
            if (loginLink) loginLink.hidden = false;
            if (action) action.hidden = false;
        } else {
            throw new Error("Unable to check your login session.");
        }
    } catch (error) {
        console.error("Testimonial session check failed:", error);
        form.hidden = true;
        showStatus("We couldn't verify your login. Please refresh and try again.");
    }

    // Submit the testimonial using the existing Django session helper.
    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = messageInput.value.trim();

        if (!message) {
            showStatus("Please enter your testimonial.");
            messageInput.focus();
            return;
        }

        if (message.length > 1000) {
            showStatus("Your testimonial must not exceed 1000 characters.");
            return;
        }

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Submitting...";
        }

        try {
            const result = await fastCarsPostAuth(
                "/accounts/testimonials/submit/",
                { message: message }
            );

            showStatus(
                result.message ||
                "Thank you! Your testimonial is awaiting admin approval.",
                true
            );

            form.reset();

            if (charCount) {
                charCount.textContent = "0 / 1000 characters";
            }
        } catch (error) {
            console.error("Testimonial submission failed:", error);
            showStatus(
                error.message ||
                "We couldn't submit your testimonial. Please try again."
            );
        } finally {
            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = "Submit Testimonial";
            }
        }
    });
});

/* =========================================
   FAST CARS — NEWSLETTER SUBSCRIPTION
========================================= */
const subscribeForm = document.getElementById("subscribeForm");

if (subscribeForm) {
    subscribeForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const emailInput = document.getElementById("subscriberEmail");
        const button = document.getElementById("subscribeButton");
        const status = document.getElementById("subscribeStatus");

        if (!emailInput || !button || !status) return;

        const email = emailInput.value.trim().toLowerCase();

        status.textContent = "";
        status.style.color = "#ff7777";
        button.disabled = true;
        button.textContent = "Subscribing...";

        try {
            const result = await fastCarsPostAuth(
                "/accounts/subscribe/",
                { email }
            );

            status.textContent =
                result.message || "Thanks for subscribing!";
            status.style.color = "#d7ff00";
            subscribeForm.reset();
        } catch (error) {
            console.error("FAST CARS subscription failed:", error);
            status.textContent =
                error.message || "Subscription failed. Please try again.";
        } finally {
            button.disabled = false;
            button.innerHTML = "Subscribe <span>→</span>";
        }
    });
}
