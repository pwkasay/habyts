function showSaved() {
    const indicator = document.getElementById('saveIndicator');
    indicator.classList.add('show');
    setTimeout(() => indicator.classList.remove('show'), 1000);
}

// Get week context from body data attributes
const weekStart = document.body.dataset.weekStart;
const today = document.body.dataset.today;

// Determine which date to use for energy audits
// Use today if it's within the viewed week, otherwise use the viewed week's Sunday
function getEnergyDate() {
    const weekStartDate = new Date(weekStart);
    const todayDate = new Date(today);
    const weekEndDate = new Date(weekStartDate);
    weekEndDate.setDate(weekEndDate.getDate() + 6);

    // If today falls within the viewed week, use today
    if (todayDate >= weekStartDate && todayDate <= weekEndDate) {
        return today;
    }
    // Otherwise use the week's Sunday (last day)
    return weekEndDate.toISOString().split('T')[0];
}

// Week navigation
document.getElementById('prevWeek').addEventListener('click', (e) => {
    const weekDate = e.target.dataset.week;
    window.location.href = `/?week=${weekDate}`;
});

document.getElementById('nextWeek').addEventListener('click', (e) => {
    const weekDate = e.target.dataset.week;
    window.location.href = `/?week=${weekDate}`;
});

document.getElementById('weekPicker').addEventListener('change', (e) => {
    const selectedDate = e.target.value;
    window.location.href = `/?week=${selectedDate}`;
});

// Habit completion buttons
document.querySelectorAll('.percentage-buttons').forEach(container => {
    container.querySelectorAll('.pct-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const habitId = container.dataset.habit;
            const date = container.dataset.date;
            const pct = btn.dataset.pct;

            // Update UI
            container.querySelectorAll('.pct-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Save to server
            await fetch('/save_completion', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({habitId, date, percentage: parseInt(pct)})
            });

            showSaved();
            location.reload(); // Refresh to update completion percentage
        });
    });
});

// Energy audit buttons
document.querySelectorAll('.energy-slider').forEach(slider => {
    slider.querySelectorAll('.energy-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const dimension = slider.dataset.dimension;
            const value = btn.dataset.value;
            const energyDate = getEnergyDate();

            // Update UI
            slider.querySelectorAll('.energy-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Save to server
            await fetch('/save_energy', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({dimension, value: parseInt(value), date: energyDate})
            });

            showSaved();
        });
    });
});

// Reflection text areas
['energy-gave', 'energy-drained', 'adjust-next'].forEach(id => {
    const textarea = document.getElementById(id);
    let timeout;
    textarea.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(async () => {
            await fetch('/save_reflection', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    field: id.replace('-', '_'),
                    value: textarea.value,
                    week_start: weekStart
                })
            });
            showSaved();
        }, 1000); // Save 1 second after stopping typing
    });
});
