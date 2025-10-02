# Determine whether a list of purchases are within our budget or not
# Name: Amanda Nguyen
# Date: 10/1/2025

recent_purchases = [36.13, 23.87, 183.35, 22.93, 11.62]
budget = 50
total_spent = 0
for purchase in recent_purchases:
    total_spent += purchase

def check_budget(purchases, budget):
    total_spent = sum(purchases)
    if total_spent > budget:
        return f"You spent ${total_spent:.2f} which is over your budget of ${budget:.2f}"
    else:
        return f"You spent ${total_spent:.2f} which is within your budget of ${budget:.2f}"

print(check_budget([36.13, 23.87, 183.35, 22.93, 11.62], 50))
print(check_budget([10, 20, 30], 100))
print(check_budget([100, 200, 300], 500))