const currentDate = new Date();
let currentMonth = currentDate.getMonth();
let currentYear = currentDate.getFullYear();

const monthNames = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December"
];

// Sample tasks data
const tasks = {
  "2025-07-21": ["Finish project ✅", "Call with mentor ☎️", "Workout 🏋️"],
  "2025-07-25": ["Team meeting 🧑‍💼", "Grocery shopping 🛒"]
};

const calendarHeader = document.getElementById("calendar-header");
const calendarDays = document.getElementById("calendar-days");
const taskContainer = document.getElementById("task-view");

function generateCalendar(month, year) {
  const firstDay = new Date(year, month, 1).getDay(); // 0 (Sun) to 6 (Sat)
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  calendarHeader.textContent = `${monthNames[month]} ${year}`;
  calendarDays.innerHTML = "";

  for (let i = 0; i < firstDay; i++) {
    const emptyCell = document.createElement("div");
    emptyCell.classList.add("empty");
    calendarDays.appendChild(emptyCell);
  }

  for (let day = 1; day <= daysInMonth; day++) {
    const dayElem = document.createElement("div");
    dayElem.classList.add("day");
    dayElem.textContent = day;

    // Highlight today's date
    if (
      day === currentDate.getDate() &&
      month === currentDate.getMonth() &&
      year === currentDate.getFullYear()
    ) {
      dayElem.classList.add("today");
    }

    // Add click to show tasks
    dayElem.addEventListener("click", () => {
      const dateKey = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
      showTasks(dateKey);
      highlightSelectedDate(dayElem);
    });

    calendarDays.appendChild(dayElem);
  }
}

// Highlight the selected date
function highlightSelectedDate(selectedElem) {
  const allDays = document.querySelectorAll(".day");
  allDays.forEach(day => day.classList.remove("selected"));
  selectedElem.classList.add("selected");
}

// Show tasks for selected date
function showTasks(dateStr) {
  const taskList = tasks[dateStr] || ["No tasks for this day."];
  taskContainer.innerHTML = `
    <h3>📝 Tasks for ${dateStr}</h3>
    <ul>
      ${taskList.map(task => `<li>${task}</li>`).join("")}
    </ul>
  `;
}

// Event listeners for navigation
document.getElementById("prev").addEventListener("click", () => {
  if (currentMonth === 0) {
    currentMonth = 11;
    currentYear--;
  } else {
    currentMonth--;
  }
  generateCalendar(currentMonth, currentYear);
});

document.getElementById("next").addEventListener("click", () => {
  if (currentMonth === 11) {
    currentMonth = 0;
    currentYear++;
  } else {
    currentMonth++;
  }
  generateCalendar(currentMonth, currentYear);
});

// "📍 Today" button
document.getElementById("goToday").addEventListener("click", () => {
  currentMonth = currentDate.getMonth();
  currentYear = currentDate.getFullYear();
  generateCalendar(currentMonth, currentYear);
  showTasks(`${currentYear}-${String(currentMonth + 1).padStart(2, "0")}-${String(currentDate.getDate()).padStart(2, "0")}`);
});

// Initial load
generateCalendar(currentMonth, currentYear);
