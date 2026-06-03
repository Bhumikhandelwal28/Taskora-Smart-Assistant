document.addEventListener("DOMContentLoaded", () => {
  const habitInput = document.getElementById("habitInput");
  const addHabitBtn = document.getElementById("addHabitBtn");
  const habitList = document.getElementById("habitList");
  const toggleMode = document.getElementById("toggleMode");
  const viewBtns = document.querySelectorAll(".view-btn");

  let habits = JSON.parse(localStorage.getItem("habits")) || [];
  let currentView = "daily";

  const saveHabits = () => localStorage.setItem("habits", JSON.stringify(habits));

  const renderHabits = () => {
    habitList.innerHTML = "";
    habits.forEach((habit, index) => {
      const card = document.createElement("div");
      card.classList.add("habit-card");

      const title = document.createElement("h3");
      title.textContent = habit.name;

      const days = document.createElement("div");
      days.classList.add("habit-days");

      let dayCount = currentView === "daily" ? 7 : currentView === "weekly" ? 4 : 12;
      for (let i = 0; i < dayCount; i++) {
        const day = document.createElement("div");
        day.classList.add("day");
        if (habit.progress.includes(i)) day.classList.add("active");

        day.addEventListener("click", () => {
          if (habit.progress.includes(i)) {
            habit.progress = habit.progress.filter(d => d !== i);
          } else {
            habit.progress.push(i);
          }
          saveHabits();
          renderHabits();
        });

        days.appendChild(day);
      }

      card.appendChild(title);
      card.appendChild(days);
      habitList.appendChild(card);
    });
  };

  addHabitBtn.addEventListener("click", () => {
    const habitName = habitInput.value.trim();
    if (habitName === "") return;

    habits.push({ name: habitName, progress: [] });
    habitInput.value = "";
    saveHabits();
    renderHabits();
  });

  toggleMode.addEventListener("click", () => {
    document.body.classList.toggle("dark-mode");
  });

  viewBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      viewBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      currentView = btn.dataset.view;
      renderHabits();
    });
  });

  renderHabits();
});
