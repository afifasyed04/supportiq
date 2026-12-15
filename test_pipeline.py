from app.services.llm import generate_query_plan
from app.services.query_engine import run_query
from app.core.database import get_reference_date

print("Step 1: Getting reference date...")
reference = get_reference_date()
print("Reference date:", reference)

print("\nStep 2: Connecting to Groq...")
plan = generate_query_plan(
    "How many tickets are currently open?",
    reference
)

print("\nStep 3: Generated query plan:")
print(plan.model_dump())

print("\nStep 4: Executing SQL query...")
result = run_query(plan, reference)

print("\nGenerated SQL:")
print(result["sql"])

print("\nFinal result:")
print(result["data"])