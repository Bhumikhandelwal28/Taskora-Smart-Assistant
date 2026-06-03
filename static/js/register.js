document.addEventListener("DOMContentLoaded", function () {
  const form = document.querySelector("form");
  const password = document.getElementById("password");
  const confirmPassword = document.getElementById("confirm_password");
  const errorMsg = document.getElementById("password_error");

  // Form validation
  form.addEventListener("submit", function (event) {
    if (password.value !== confirmPassword.value) {
      console.log("Passwords dont match");
      event.preventDefault(); // stop form submission
      errorMsg.innerHTML = "Passwords do not match";
      errorMsg.style.display = "block";
    } else {
      errorMsg.textContent = "";
      errorMsg.style.display = "none";
    }
  });

  // Toggle password visibility
  window.togglePassword = function (fieldId) {
    const passwordField = document.getElementById(fieldId);
    passwordField.type = passwordField.type === "password" ? "text" : "password";
  };
});
