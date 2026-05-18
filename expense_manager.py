import json
import uuid


class Expense:

    def __init__(self, category, amount):
        self.expense_id = str(uuid.uuid4())
        self.category = category
        self.amount = amount

    def to_dict(self):

        return {
            "expense_id": self.expense_id,
            "category": self.category,
            "amount": self.amount
        }


class ExpenseManager:

    def __init__(self, filename="expenses.json"):

        self.filename = filename
        self.expenses = self.load_expenses()

    def load_expenses(self):

        try:

            with open(self.filename, "r") as file:
                return json.load(file)

        except:
            return []

    def save_expenses(self):

        with open(self.filename, "w") as file:
            json.dump(self.expenses, file, indent=4)

    def add_expense(self, category, amount):

        expense = Expense(category, amount)

        self.expenses.append(expense.to_dict())

        self.save_expenses()

    def delete_expense(self, expense_id):

        self.expenses = [
            exp for exp in self.expenses
            if exp["expense_id"] != expense_id
        ]

        self.save_expenses()

    def get_expenses(self):

        return self.expenses