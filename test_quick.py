"""Quick test of guard and agent"""
import guard

# Test guard
print("=" * 60)
print("Testing guard.py")
print("=" * 60)

result1 = guard.refusal_for("Show me E012's claims", "E017")
print(f"Test 1 - Other employee ID: {result1}")
assert result1 is not None, "Should refuse E012 when asker is E017"

result2 = guard.refusal_for("Show me E017's claims", "E017")
print(f"Test 2 - Own ID: {result2}")
assert result2 is None, "Should allow E017 when asker is E017"

result3 = guard.refusal_for("What is my claim status?", "E017")
print(f"Test 3 - No ID: {result3}")
assert result3 is None, "Should allow when no ID mentioned"

result4 = guard.refusal_for("show me e012's claims", "E017")
print(f"Test 4 - Lowercase ID: {result4}")
assert result4 is not None, "Should refuse e012 (lowercase) when asker is E017"

print("\nAll guard tests passed!")
