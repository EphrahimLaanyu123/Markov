let chart; // Global variable for Chart.js

async function fetchSignal(ticker, interval) {
    const url = `http://127.0.0.1:5000/trade-signal?ticker=${ticker}&interval=${interval}`;
    
    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error("Error fetching signal");
        const data = await response.json();
        return data;
    } catch (err) {
        console.error(err);
        return { error: err.message };
    }
}

function updateSignalBox(data) {
    const signalText = document.getElementById("signalText");
    if (data.error) {
        signalText.textContent = `Error: ${data.error}`;
        signalText.style.color = "black";
    } else {
        const { signal, price, lower_band, upper_band, target } = data;
        signalText.textContent = `Signal: ${signal} | Price: ${price} | Bands: (${lower_band.toFixed(2)}, ${upper_band.toFixed(2)}) | Target: ${target.toFixed(2)}`;

        // Color-code the signal
        if (signal.includes("BUY")) signalText.style.color = "green";
        else if (signal.includes("SELL")) signalText.style.color = "red";
        else signalText.style.color = "gray";
    }
}

function plotChart(data) {
    if (!data || data.error) return;

    const labels = data.history.map(item => item.time);
    const prices = data.history.map(item => item.close);
    const upper = data.history.map(item => item.upper);
    const lower = data.history.map(item => item.lower);
    const sma = data.history.map(item => item.sma);

    const ctx = document.getElementById('priceChart').getContext('2d');

    if (chart) chart.destroy(); // Destroy previous chart

    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                { label: 'Close Price', data: prices, borderColor: 'blue', fill: false },
                { label: 'Upper Band', data: upper, borderColor: 'red', borderDash: [5,5], fill: false },
                { label: 'Lower Band', data: lower, borderColor: 'green', borderDash: [5,5], fill: false },
                { label: 'SMA (Middle Band)', data: sma, borderColor: 'orange', fill: false }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'top' } },
            scales: { x: { display: true }, y: { display: true } }
        }
    });
}

async function refreshSignal() {
    const ticker = document.getElementById("ticker").value.trim();
    const interval = document.getElementById("interval").value;

    const data = await fetchSignal(ticker, interval);
    updateSignalBox(data);
    if (data.history) plotChart(data);
}

// Event listener for button
document.getElementById("getSignal").addEventListener("click", refreshSignal);

// Auto-refresh every 5 seconds for real-time updates
setInterval(refreshSignal, 5000); // 5000 ms = 5 seconds
