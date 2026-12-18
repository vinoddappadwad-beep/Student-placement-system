function filterJobs() {
    const query = document.getElementById("jobSearch").value.toLowerCase().trim();
    const cards = document.querySelectorAll(".job-card");

    cards.forEach((card) => {
        const text = card.getAttribute("data-search") || "";
        card.style.display = text.includes(query) ? "flex" : "none";
    });
}

async function applyForJob(jobId) {
    try {
        const response = await fetch("/apply/" + jobId, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            }
        });
        const data = await response.json();
        alert(data.message);
        if (response.ok) {
            window.location.href = "/dashboard";
        }
    } catch (err) {
        alert("अर्ज करताना त्रुटी आली. पुन्हा प्रयत्न करा.");
    }
}
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".apply-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            const jobId = btn.getAttribute("data-job-id");
            applyForJob(jobId);
        });
    });
});
