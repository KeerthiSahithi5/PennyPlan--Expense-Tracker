let monthlyChart = null;
let categoryChart = null;

function getSelectedMonth() {
    const select = document.getElementById("monthSelect");
    return select ? select.value : "all";
}

async function loadMonthlyChart() {
    const month = getSelectedMonth();
    const response = await fetch(`/api/monthly-expenses?month=${month}`);
    const result = await response.json();

    const labels = result.data.map(item => item.month);
    const values = result.data.map(item => item.total);

    const ctx = document.getElementById("monthlyChart");

    // Destroy old chart if exists
    if (monthlyChart) {
        monthlyChart.destroy();
    }

    monthlyChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Monthly Expenses",
                data: values,
                borderWidth: 2,
                tension: 0.3   // smooth curve (Bolt-like)
            }]
        },
        options: {
            maintainAspectRatio: false
        }
    });
}

async function loadCategoryChart() {
    const month = getSelectedMonth();
    const response = await fetch(`/api/category-expenses?month=${month}`);
    const result = await response.json();

    const labels = result.data.map(item => item.category);
    const values = result.data.map(item => item.total);

    const ctx = document.getElementById("categoryChart");

    // Destroy old chart if exists
    if (categoryChart) {
        categoryChart.destroy();
    }

    categoryChart = new Chart(ctx, {
        type: "pie",
        data: {
            labels: labels,
            datasets: [{
                data: values
            }]
        },
        options: {
            maintainAspectRatio: false
        }
    });
}

function reloadCharts() {
    loadMonthlyChart();
    loadCategoryChart();
}

window.onload = function () {
    loadMonthlyChart();
    loadCategoryChart();
};
