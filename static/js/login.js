document.addEventListener("DOMContentLoaded", function () {
  const form = document.getElementById("login-form");
  const username = form.querySelector("input[name='username']");
  const password = form.querySelector("input[name='password']");
  const errorMsg = document.getElementById("login_error");

  form.addEventListener("submit", function (event) {
    if (!username.value.trim() || !password.value.trim()) {
      event.preventDefault();
      errorMsg.textContent = "Please enter both username and password.";
      errorMsg.style.display = "block";
    } else {
      errorMsg.textContent = "";
      errorMsg.style.display = "none";
    }
  });
});
