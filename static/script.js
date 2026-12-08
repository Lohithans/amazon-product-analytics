    
// OVERVIEW CHARTS
const overviewData = document.getElementById("overview-chart-data");

if (overviewData && typeof Chart !== "undefined") {

    const discountLabels = JSON.parse(
        overviewData.dataset.discountLabels
    );

    const discountValues = JSON.parse(
        overviewData.dataset.discountValues
    );

    const categoryLabels = JSON.parse(
        overviewData.dataset.categoryLabels
    );

    const categoryValues = JSON.parse(
        overviewData.dataset.categoryValues
    );

    // Products by Discount Range
    const discountCanvas = document.getElementById("discountChart");

    if (discountCanvas) {
        new Chart(discountCanvas, {
            type: "bar",
            data: {
                labels: discountLabels,
                datasets: [{
                    label: "Number of Products",
                    data: discountValues,
                    backgroundColor: "#1e3a8a",
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    // Category-wise Product Distribution
    const categoryCanvas = document.getElementById("categoryChart");

    if (categoryCanvas) {
        new Chart(categoryCanvas, {
            type: "doughnut",
            data: {
                labels: categoryLabels,
                datasets: [{
                    label: "Products",
                    data: categoryValues,
                    backgroundColor: [
                        "#1e3a8a",
                        "#f59e0b",
                        "#0f766e",
                        "#8b5cf6",
                        "#ec4899",
                        "#06b6d4",
                        "#84cc16",
                        "#f97316"
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }
}

    // Professional Pricing Comparison Chart
    const pricingChartData = document.getElementById("pricing-chart-data");

    if (pricingChartData && typeof Chart !== "undefined") {

        const labels = JSON.parse(pricingChartData.dataset.labels);
        const actualPrices = JSON.parse(pricingChartData.dataset.actualPrices);
        const discountedPrices = JSON.parse(pricingChartData.dataset.discountedPrices);
        const savings = JSON.parse(pricingChartData.dataset.savings);

        const pricingCanvas = document.getElementById("pricingComparisonChart");

        if (pricingCanvas) {
            new Chart(pricingCanvas, {
                type: "bar",
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: "Actual Price",
                            data: actualPrices,
                            backgroundColor: "#1e3a8a",
                            borderRadius: 6
                        },
                        {
                            label: "Discounted Price",
                            data: discountedPrices,
                            backgroundColor: "#f59e0b",
                            borderRadius: 6
                        },
                        {
                            label: "You Save",
                            data: savings,
                            backgroundColor: "#0f766e",
                            borderRadius: 6
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: "bottom"
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return context.dataset.label + ": ₹" +
                                        Number(context.raw).toLocaleString("en-IN");
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: function(value) {
                                    return "₹" + Number(value).toLocaleString("en-IN");
                                }
                            },
                            title: {
                                display: true,
                                text: "Price in Rupees (₹)"
                            }
                        }
                    }
                }
            });
        }
    }

    // Discount Percentage Bar Chart
    const discountPercentageData =
        document.getElementById("discount-percentage-data");

    if (discountPercentageData && typeof Chart !== "undefined") {

        const discountLabels = JSON.parse(
            discountPercentageData.dataset.labels
        );

        const discountValues = JSON.parse(
            discountPercentageData.dataset.values
        );

        const discountCanvas =
            document.getElementById("discountPercentageChart");

        if (discountCanvas) {
            new Chart(discountCanvas, {
                type: "bar",
                data: {
                    labels: discountLabels,
                    datasets: [{
                        label: "Discount Percentage",
                        data: discountValues,
                        backgroundColor: "#0f766e",
                        borderRadius: 7
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return "Discount: " + context.raw + "%";
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: {
                                callback: function(value) {
                                    return value + "%";
                                }
                            }
                        }
                    }
                }
            });
        }
    }

    console.log("Amazon Analytics loaded successfully.");

