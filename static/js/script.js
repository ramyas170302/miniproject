
document.addEventListener("DOMContentLoaded", function () {

    // Get complaint textarea
    const complaint = document.getElementById("complaint");

    // Get complaint form
    const form = document.querySelector("form");

    // Create character counter
    if (complaint) {

        const counter = document.createElement("p");

        counter.className = "hint";

        complaint.insertAdjacentElement("afterend", counter);

        function updateCounter() {

            const currentLength = complaint.value.length;

            counter.textContent =
                currentLength + " / 2000 characters";

        }

        complaint.addEventListener("input", updateCounter);

        updateCounter();
    }

    // Form validation and confirmation
    if (form && complaint) {

        form.addEventListener("submit", function (event) {

            const complaintText = complaint.value.trim();

            if (complaintText.length === 0) {

                event.preventDefault();

                alert("Please enter your complaint.");

                return;
            }

            if (complaintText.length > 2000) {

                event.preventDefault();

                alert("Complaint must not exceed 2000 characters.");

                return;
            }

            const confirmed = confirm(
                "Are you sure you want to submit your complaint?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    }

});
