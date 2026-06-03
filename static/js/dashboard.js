function startListening() {
  const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  recognition.lang = 'en-US';
  recognition.interimResults = false;

  recognition.onresult = function(event) {
    const transcript = event.results[0][0].transcript;
    document.getElementById("taskInput").value = transcript;
  };

  recognition.onerror = function(event) {
    alert("Voice recognition error: " + event.error);
  };

  recognition.start();
}


  document.getElementById("greeting").textContent = greeting;
const username = localStorage.getItem('username') || 'User';
    document.getElementById('greeting').textContent = `Hello, ${username}! 👋`;

    // Today's Date
    const today = new Date();
    const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    document.getElementById('date').textContent = today.toLocaleDateString('en-US', options);

       const modal = document.getElementById("taskModal");
    const tagInput = document.getElementById("tagInput");
    const tagArea = document.getElementById("tagArea");
    const popup = document.getElementById("popup");

    let tags = [];

    function openModal() {
      modal.style.display = "flex";
    }

    function closeModal() {
      modal.style.display = "none";
      resetForm();
    }

    tagInput.addEventListener("keypress", function(e) {
      if (e.key === "Enter" && tagInput.value.trim() !== "") {
        e.preventDefault();
        tags.push(tagInput.value.trim());
        updateTags();
        tagInput.value = "";
      }
    });

    function updateTags() {
      tagArea.innerHTML = "";
      tags.forEach(tag => {
        const el = document.createElement("span");
        el.className = "tag";
        el.innerText = tag;
        tagArea.appendChild(el);
      });
    }

    function submitTask() {
      const title = document.getElementById("taskTitle").value;
      if (title.trim() === "") {
        alert("Please enter a task title!");
        return;
      }

      popup.style.display = "block";
      setTimeout(() => popup.style.display = "none", 2000);

      closeModal();
    }

    function resetForm() {
      document.getElementById("taskTitle").value = "";
      document.getElementById("reminderTime").value = "";
      document.getElementById("toneSelect").value = "";
      document.getElementById("isImportant").checked = false;
      tags = [];
      updateTags();
    }
function toggleSidebar() {
      document.getElementById("sidebar").classList.toggle("open");
    }

    function toggleSubmenu(id) {
      const menu = document.getElementById(id);
      menu.style.display = menu.style.display === "flex" ? "none" : "flex";
    }

    function toggleDarkMode(el) {
      document.body.classList.toggle("dark-mode");
    }

    function changeLanguage(lang) {
      alert("Language changed to: " + lang);
      // Insert real translation logic here (i18n lib or API)
    }

 