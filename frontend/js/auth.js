window.API_BASE = "http://127.0.0.1:8000";

async function register() {

    console.log("Register clicked");

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    if (!email || !password) {
        alert("Fill all fields");
        return;
    }

    try {

        const response = await fetch(`${API_BASE}/auth/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (response.ok) {
            alert("Registered successfully!");
            window.location.href = "login.html";
        } else {
            alert(data.detail || "Registration failed");
        }

    } catch (error) {
        console.error(error);
        alert("Backend connection failed");
    }
}

async function login() {

    console.log("Login clicked");

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {

        const response = await fetch(`${API_BASE}/auth/login`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (response.ok) {
            localStorage.setItem("access_token", data.access_token);
            window.location.href = "dashboard.html";
        } else {
            alert("Invalid credentials");
        }

    } catch (error) {
        console.error(error);
        alert("Backend connection failed");
    }
}

function logout() {
    localStorage.removeItem("access_token");
    window.location.href = "login.html";
}