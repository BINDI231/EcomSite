// ================= CATEGORY DROPDOWN TOGGLE =================

function toggleCategoryList() {
    const box = document.getElementById("category-list");

    // Toggle open/close
    if (box.style.display === "flex") {
        box.style.display = "none";
    } else {
        box.style.display = "flex";
    }
}
// ================= CLOSE CATEGORY LIST WHEN CLICK OUTSIDE =================

document.addEventListener("click", function (event) {
    const box = document.getElementById("category-list");
    const btn = document.querySelector(".cat-btn");

    // If clicking outside the category dropdown AND not on the button
    if (box && btn && !box.contains(event.target) && !btn.contains(event.target)) {
        box.style.display = "none";
    }
});

// ================= OPTIONAL: SMOOTH DROPDOWN ANIMATION (if needed later) =================
// You can enable animation by adding these lines in CSS:
//
// .category-list {
//     transition: all 0.3s ease-in-out;
// }
//
// This JS part will handle animation smoothly.
//

