$("#expenseForm").submit(function (e) {

    e.preventDefault();

    $.post("/add", $(this).serialize(), function () {

        location.reload();

    });

});


function deleteExpense(id) {

    $.ajax({

        url: "/delete/" + id,
        type: "DELETE",

        success: function () {

            location.reload();

        }

    });

}


fetch("/expenses")
.then(response => response.json())
.then(data => {

    const categories = {};

    data.forEach(expense => {

        if (categories[expense.category]) {

            categories[expense.category] += parseFloat(expense.amount);

        } else {

            categories[expense.category] = parseFloat(expense.amount);

        }

    });

    const ctx = document.getElementById("expenseChart");

    new Chart(ctx, {

        type: "pie",

        data: {

            labels: Object.keys(categories),

            datasets: [{
                data: Object.values(categories)
            }]
        }

    });

});