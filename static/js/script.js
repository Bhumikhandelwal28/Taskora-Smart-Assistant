
  const quotes = [
      "Stay focused and never give up!",
      "Consistency beats motivation.",
      "Track it, or forget it!",
      "Small steps = big results.",
    ];
    let quoteIndex = 0;
    setInterval(() => {
      quoteIndex = (quoteIndex + 1) % quotes.length;
      document.getElementById("quoteSlider").innerText = `"${quotes[quoteIndex]}"`;
    }, 4000);
    const title = document.getElementById('title');
    const desc = document.getElementById('desc');

    const contentMap = {
      one: {
        title: "Take Action, Get Things Done",
        desc: "Set one-time reminders effortlessly for any upcoming task. Taskora ensures you never miss it – just set, relax, and let it ping!"
      },
      repeat: {
        title: "Build Habits That Stick",
        desc: "Want a reminder every day, week or month? Use recurring reminders to build consistency and keep long-term goals alive."
      },
      location: {
        title: "Smarter Reminders, Smarter You",
        desc: "Let Taskora remind you when you arrive or leave a location. Whether it’s buying groceries or picking someone up — we’ve got it!"
      }
    };

    function toggleReminder(button, mode) {
      document.querySelectorAll('.toggle-buttons button').forEach(btn => btn.classList.remove('active'));
      button.classList.add('active');

      title.innerText = contentMap[mode].title;
      desc.innerText = contentMap[mode].desc;
    }
