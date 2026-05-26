from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

intents = [
    "SELECT", "COUNT", "AGGREGATE", "HAVING",
    "WINDOW_RUNNING", "WINDOW_RANK", "WINDOW_LAG",
    "EXCLUSION", "JOIN", "SUBQUERY"
]

seed_examples = {
    "SELECT": [
        "show me all customers",
        "list all products",
        "get all orders",
        "fetch all records from orders table",
        "display customer details",
        "show today's sales records",
        "list active employees",
        "get all pending invoices",
        "display inventory stock details",
        "show top selling products",
        "fetch customer contact information",
        "list all suppliers",
        "show recent transactions",
        "display order shipment status",
        "get employee attendance records",
        "show all returned orders",
        "list products under electronics category",
        "display all branches in south region",
        "show payment details for last month",
        "get orders placed this week"
    ],

    "COUNT": [
        "how many customers do we have",
        "count all orders",
        "how many users signed up today",
        "total number of products in stock",
        "count distinct customers who ordered",
        "count pending support tickets",
        "how many employees joined this year",
        "count orders by region",
        "total number of invoices generated",
        "count products out of stock",
        "how many deliveries were delayed",
        "count active subscriptions",
        "total number of suppliers",
        "count cancelled orders",
        "how many customers purchased this month",
        "count distinct products sold",
        "total branches in each city",
        "count users logged in today",
        "how many returns were processed",
        "count customers with premium membership"
    ],

    "AGGREGATE": [
        "total sales by product",
        "average order amount per customer",
        "sum of revenue per region",
        "minimum price of products by category",
        "maximum order value per month",
        "total profit by department",
        "average delivery time by warehouse",
        "sum of monthly expenses",
        "average salary by designation",
        "maximum sales achieved by employee",
        "minimum stock available per warehouse",
        "total discounts given by category",
        "average customer rating per product",
        "monthly revenue growth",
        "total tax collected by state",
        "average purchase frequency per customer",
        "highest selling category this year",
        "sum of refunds processed",
        "average inventory holding cost",
        "total revenue by sales channel"
    ],

    "HAVING": [
        "customers who placed more than 3 orders",
        "products with total sales greater than 1000",
        "customers who spent at least 500",
        "categories with more than 10 products",
        "products sold more than 50 times",
        "employees with sales above 100000",
        "regions with revenue greater than 1 million",
        "customers with more than 5 support tickets",
        "products with average rating below 3",
        "suppliers supplying more than 100 items",
        "branches with more than 50 employees",
        "warehouses storing over 1000 units",
        "customers with returns greater than 5",
        "months where revenue exceeded target",
        "products generating profit above 50000",
        "cities with more than 100 customers",
        "salespersons closing more than 20 deals",
        "vendors with delayed shipments over 10",
        "categories contributing more than 20 percent of sales",
        "employees working more than 200 hours this month"
    ],

    "WINDOW_RUNNING": [
        "running total of sales by date",
        "cumulative revenue over time",
        "year to date sales per customer",
        "cumulative sum of orders per product",
        "running average of order amounts by month",
        "running profit by quarter",
        "cumulative customer registrations",
        "daily running expense total",
        "running balance for each account",
        "cumulative inventory movement",
        "running shipment count by warehouse",
        "year to date revenue by branch",
        "running total of refunds",
        "cumulative sales by employee",
        "running average customer satisfaction score",
        "cumulative website visits by day",
        "running stock level per product",
        "running payroll expenses",
        "cumulative production output",
        "running total of subscription renewals"
    ],

    "WINDOW_RANK": [
        "top 5 customers by revenue",
        "rank products by total sales",
        "second highest order amount",
        "top 3 products per category using dense rank",
        "rank customers by spending within each region",
        "top performing employees by sales",
        "rank branches by monthly profit",
        "top 10 suppliers by delivery volume",
        "highest paid employees in each department",
        "rank products based on customer ratings",
        "top selling brands this quarter",
        "rank warehouses by inventory turnover",
        "top customers by order frequency",
        "rank cities by revenue contribution",
        "top categories by profit margin",
        "rank sales reps within each territory",
        "top viewed products on website",
        "rank vendors by delivery performance",
        "top campaigns by lead generation",
        "rank stores by yearly sales growth"
    ],

    "WINDOW_LAG": [
        "month over month sales growth",
        "difference in revenue from last month",
        "compare this month orders to previous month",
        "week over week growth in customers",
        "year over year revenue change per product",
        "compare daily website traffic with previous day",
        "monthly employee attrition comparison",
        "difference in inventory from previous week",
        "compare quarterly profits with previous quarter",
        "growth in active users month over month",
        "sales difference between consecutive months",
        "previous order value for each customer",
        "revenue decline compared to last year",
        "compare current stock with previous stock level",
        "difference in customer satisfaction scores",
        "month over month subscription growth",
        "weekly comparison of support tickets",
        "difference in shipment delays from previous month",
        "compare branch performance year over year",
        "change in average order value over time"
    ],

    "EXCLUSION": [
        "customers who never placed an order",
        "products with no sales",
        "users who have not purchased in last 6 months",
        "orders without any items",
        "products never ordered by any customer",
        "employees without assigned projects",
        "customers with no activity this year",
        "inactive users who never logged in",
        "suppliers with no deliveries",
        "stores without sales this month",
        "branches with no employees",
        "products without inventory records",
        "orders not yet shipped",
        "customers without email addresses",
        "employees who never attended training",
        "vendors without active contracts",
        "products never reviewed by customers",
        "accounts with no transactions",
        "users who did not renew subscription",
        "warehouses without stock movement"
    ],

    "JOIN": [
        "show customers with their orders",
        "list products along with order details",
        "get customer names with their purchase history",
        "show order items with product names and prices",
        "match customers with their most recent order date",
        "show employees with department names",
        "list invoices with customer details",
        "get shipment details with courier information",
        "show sales data with product categories",
        "combine employee salary with attendance records",
        "display customer support tickets with agent names",
        "show supplier details with delivered products",
        "list payments with invoice status",
        "show branch managers with branch locations",
        "combine orders with payment transactions",
        "show inventory with warehouse details",
        "display users with subscription plans",
        "show marketing campaigns with lead counts",
        "list projects with assigned employees",
        "display product reviews with customer names"
    ],

    "SUBQUERY": [
        "find customers who spent more than average",
        "products priced above average price",
        "orders greater than average order amount",
        "customers whose total spending exceeds company average",
        "products that have never appeared in any order",
        "employees earning above department average salary",
        "branches performing better than average revenue",
        "products with stock lower than average inventory",
        "customers who ordered the most expensive product",
        "suppliers with delivery delays above average",
        "employees with attendance below company average",
        "stores with sales higher than regional average",
        "customers who placed orders in every month",
        "products sold in all regions",
        "departments with highest average performance score",
        "employees with more projects than average",
        "orders containing products above average price",
        "customers with highest spending in each city",
        "products generating less than average profit",
        "vendors with ratings above average"
    ]
}
def generate_examples(intent, seeds, n=20):
    prompt = f"""Generate {n} natural language questions that a business user would ask about a database.
All questions should require the SQL intent: {intent}

Seed examples:
{chr(10).join(seeds)}

Rules:
- Each question must be unique
- Keep questions short and natural
- Questions should be about customers, orders, products, or sales
- Return ONLY a JSON array of strings
- No explanation, no notes, no markdown, just the raw JSON array starting with [ and ending with ]
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0.7,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    text = response.choices[0].message.content.strip()
    
    try:
        # Extract just the JSON array
        start = text.index('[')
        end = text.rindex(']') + 1
        json_str = text[start:end]
        examples = json.loads(json_str)
        return examples
    except Exception as e:
        print(f"Failed to parse response for {intent}: {e}")
        return []
if __name__ == "__main__":
    all_data = []
    
    for intent in intents:
        print(f"Generating examples for {intent}...")
        examples = generate_examples(intent, seed_examples[intent])
        for ex in examples:
            all_data.append((ex, intent))
        print(f"Got {len(examples)} examples")
    
    # Save to file
    with open("src/generated_data.py", "w") as f:
        f.write("generated_data = [\n")
        for text, label in all_data:
            clean = text.replace('"', '\\"')
            f.write(f'    ("{clean}", "{label}"),\n')
        f.write("]\n")
    
    print(f"Total generated: {len(all_data)}")
    print("Saved to src/generated_data.py")