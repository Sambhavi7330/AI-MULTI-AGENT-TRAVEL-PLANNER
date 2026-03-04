const API_BASE = "http://127.0.0.1:8000";

let chartInstance = null;
let lastGeneratedPlan = null;

/* ===========================
   GENERATE PLAN
=========================== */
async function generatePlan() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("Not logged in");
        return;
    }

    const duration_days = parseInt(document.getElementById("duration").value);
    const budget = parseInt(document.getElementById("budget").value);
    const people = parseInt(document.getElementById("people").value);

if (!duration_days || !budget || !people) {
    alert("Please enter valid Days, Budget and People");
    return;
}
    /* ===========================
       CITY SUGGESTION (POPUP)
    =========================== */
    try {
        const cityResponse = await fetch(`${API_BASE}/suggest-cities`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ budget })
        });

        if (cityResponse.ok) {
            const cityData = await cityResponse.json();

            if (cityData.cities && cityData.cities.length > 0) {

                let options = "";

                cityData.cities.forEach(city => {
                    options += `${city.name} (Rs.${city.budget})\n`;
                });

                const selectedCity = prompt("Choose destination:\n" + options);

                if (selectedCity) {
                    document.getElementById("destination").value = selectedCity;
                }
            }
        }
    } catch (err) {
        console.log("City suggestion skipped");
    }

    const destination = document.getElementById("destination").value;

    try {

        const response = await fetch(`${API_BASE}/plan`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + token
            },
            body: JSON.stringify({
                destination,
                duration_days,
                budget,
                people
            })
        });

        const data = await response.json();

        if (!response.ok) {
            alert("Backend error");
            return;
        }

        lastGeneratedPlan = data.result;

        if (data.result.itinerary)
            renderItinerary(data.result.itinerary);

        if (data.result.cost_breakdown)
            renderBudget(data.result.cost_breakdown);

        if (data.result.booking)
            renderBooking(data.result.booking);

        if (data.result.videos)
            renderVideos(data.result.videos);

        renderBooking();

    } catch (err) {
        console.error(err);
        alert("Connection error");
    }
}

/* ===========================
   ITINERARY
=========================== */
function renderItinerary(itineraryData) {

    let html = "";

    let daysArray = itineraryData;

    if (!Array.isArray(daysArray)) {
        if (itineraryData.itinerary)
            daysArray = itineraryData.itinerary;
        else if (itineraryData.days)
            daysArray = itineraryData.days;
        else
            return;
    }

    daysArray.forEach(day => {
        html += `<h4>Day ${day.day}</h4>`;

        day.activities.forEach(a => {
            html += `<p><strong>${a.time}</strong> - ${a.place}</p>`;
        });

        html += "<hr>";
    });

    document.getElementById("itinerary_section").innerHTML = html;
}

/* ===========================
   BUDGET
=========================== */
function renderBudget(cost) {

    const ctx = document.getElementById("budgetChart");

    if (chartInstance) {
        chartInstance.destroy();
    }

    chartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Food', 'Hotel', 'Transport', 'Flights'],
            datasets: [{
                data: [
                    cost.food_cost || 0,
                    cost.hotel_cost || 0,
                    cost.local_transport || 0,
                    cost.flight_or_train_cost || 0
                ]
            }]
        }
    });
}

/* ===========================
   BOOKING (SAFE VERSION)
=========================== */
function renderBooking() {

    const destination = document.getElementById("destination").value;

    const flightURL = "https://www.makemytrip.com/flights/";
    const hotelURL = "https://www.makemytrip.com/hotels/";
    const trainURL = "https://www.irctc.co.in/nget/train-search";

    document.getElementById("booking_section").innerHTML = `
        <div style="display:flex; gap:15px; flex-wrap:wrap;">
            <button onclick="window.open('${flightURL}', '_blank')" 
                style="padding:10px 20px; background:#00c2ff; border:none; border-radius:8px; cursor:pointer;">
                ✈ Flights
            </button>

            <button onclick="window.open('${hotelURL}', '_blank')" 
                style="padding:10px 20px; background:#00c2ff; border:none; border-radius:8px; cursor:pointer;">
                🏨 Hotels
            </button>

            <button onclick="window.open('${trainURL}', '_blank')" 
                style="padding:10px 20px; background:#00c2ff; border:none; border-radius:8px; cursor:pointer;">
                🚆 Train
            </button>
        </div>
    `;
}
/* ===========================
   VIDEOS
=========================== */
function renderVideos() {

    const destination = document.getElementById("destination").value;

    const searchURL = `https://www.youtube.com/results?search_query=${destination}+travel+vlog`;

    document.getElementById("video_section").innerHTML = `
        <div style="display:flex; flex-direction:column; gap:15px;">

            <button onclick="window.open('${searchURL}', '_blank')"
                style="padding:10px; background:#00c2ff; border:none; border-radius:8px; cursor:pointer;">
                🔎 Search ${destination} Travel Vlogs on YouTube
            </button>

            <iframe width="400" height="250"
                src="https://www.youtube.com/embed/Scxs7L0vhZ4"
                allowfullscreen>
            </iframe>

        </div>
    `;
}
/* ===========================
   EXPORT PDF
=========================== */
async function exportPDF() {

    if (!lastGeneratedPlan) {
        alert("Generate a plan first!");
        return;
    }

    const token = localStorage.getItem("access_token");

    const response = await fetch(`${API_BASE}/export-pdf`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
        },
        body: JSON.stringify(lastGeneratedPlan)
    });

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "travel_plan.pdf";
    a.click();
}

/* ===========================
   SAVE PLAN
=========================== */
async function savePlan() {

    const token = localStorage.getItem("access_token");
    const destination = document.getElementById("destination").value;

    const response = await fetch(`${API_BASE}/save-plan`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
        },
        body: JSON.stringify({ destination })
    });

    if (response.ok)
        alert("Plan saved successfully!");
    else
        alert("Error saving plan");
}

/* ===========================
   HISTORY
=========================== */
async function loadHistory() {

    const token = localStorage.getItem("access_token");

    const response = await fetch(`${API_BASE}/history`, {
        headers: { "Authorization": "Bearer " + token }
    });

    const data = await response.json();

    let html = "<h3>Your Previous Plans</h3>";

    data.forEach(plan => {
        html += `
            <div>
                <strong>${plan.destination}</strong><br>
                <small>${plan.created_at || ""}</small>
            </div>
            <hr>
        `;
    });

    document.getElementById("itinerary_section").innerHTML = html;
}

window.generatePlan = generatePlan;
window.exportPDF = exportPDF;
window.loadHistory = loadHistory;
window.savePlan = savePlan;