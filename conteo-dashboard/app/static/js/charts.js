function formatHora(hora) {
    return String(hora).padStart(2, '0') + ':00';
}

function initResumenChart(canvasId, porHora) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const labels = porHora.map(d => formatHora(d.hora));
    const subieron = porHora.map(d => d.subieron);
    const bajaron = porHora.map(d => d.bajaron);

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Subidas',
                    data: subieron,
                    backgroundColor: 'rgba(25, 135, 84, 0.7)',
                    borderColor: 'rgba(25, 135, 84, 1)',
                    borderWidth: 1,
                },
                {
                    label: 'Bajadas',
                    data: bajaron,
                    backgroundColor: 'rgba(220, 53, 69, 0.7)',
                    borderColor: 'rgba(220, 53, 69, 1)',
                    borderWidth: 1,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { stepSize: 1 },
                },
            },
            plugins: {
                legend: { position: 'top' },
            },
        },
    });
}

function initCamionChart(canvasId, porHora) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const labels = porHora.map(d => formatHora(d.hora));
    const subieron = porHora.map(d => d.subieron);
    const bajaron = porHora.map(d => d.bajaron);
    const dentroMax = porHora.map(d => d.dentro_max);

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Subidas',
                    data: subieron,
                    borderColor: 'rgba(25, 135, 84, 1)',
                    backgroundColor: 'rgba(25, 135, 84, 0.1)',
                    tension: 0.3,
                    yAxisID: 'y',
                },
                {
                    label: 'Bajadas',
                    data: bajaron,
                    borderColor: 'rgba(220, 53, 69, 1)',
                    backgroundColor: 'rgba(220, 53, 69, 0.1)',
                    tension: 0.3,
                    yAxisID: 'y',
                },
                {
                    label: 'Ocupación máx.',
                    data: dentroMax,
                    borderColor: 'rgba(13, 110, 253, 1)',
                    backgroundColor: 'rgba(13, 110, 253, 0.1)',
                    tension: 0.3,
                    yAxisID: 'y1',
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: { mode: 'index', intersect: false },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    beginAtZero: true,
                    title: { display: true, text: 'Eventos' },
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    beginAtZero: true,
                    grid: { drawOnChartArea: false },
                    title: { display: true, text: 'Pasajeros' },
                },
            },
            plugins: {
                legend: { position: 'top' },
            },
        },
    });
}
