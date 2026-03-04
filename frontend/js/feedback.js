let selectedRating = 0;

document.addEventListener("DOMContentLoaded", function () {

    const stars = document.querySelectorAll(".star");

    stars.forEach(star => {
        star.addEventListener("click", function () {

            selectedRating = this.getAttribute("data-value");

            stars.forEach(s => s.classList.remove("active"));

            for (let i = 0; i < selectedRating; i++) {
                stars[i].classList.add("active");
            }
        });
    });
});

async function submitFeedback() {

    const token = localStorage.getItem("access_token");
    const feedbackText = document.getElementById("feedback_text").value;
    const destination = document.getElementById("destination").value;

    if (!selectedRating) {
        alert("Please select star rating");
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:8000/feedback", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + token
            },
            body: JSON.stringify({
                destination: destination,
                rating: parseInt(selectedRating),
                feedback: feedbackText,
                liked_places: [],          // ✅ MUST BE LIST
                disliked_places: []        // ✅ MUST BE LIST
            })
        });

        if (response.ok) {
            alert("Feedback submitted successfully!");
            document.getElementById("feedback_text").value = "";
        } else {
            const errorText = await response.text();
            console.log("Backend error:", errorText);
            alert("Feedback failed. Check console.");
        }

    } catch (error) {
        console.log(error);
        alert("Server connection error.");
    }
}

window.submitFeedback = submitFeedback;