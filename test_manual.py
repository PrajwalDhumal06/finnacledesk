"""Manual test of the three functions."""
import json
import handler

# Test 1: Meal limit question
print("=" * 60)
print("Test 1: What is my meal limit?")
print("=" * 60)

message = {
    "text": "What is my meal limit?",
    "history": [],
    "image": None,
    "image_mime": None
}

asker = {
    "employee_id": "E012",
    "name": "Rohan Gupta"
}

response = handler.handle(message, asker)

print(f"Reply: {response['reply'][:200]}...")
print(f"\nCitations:")
for citation in response.get('citations', []):
    print(f"  - {citation['id']}: {citation['title']}")

print(f"\nConfidence: {response.get('confidence', {})}")

# Test 2: FIN-099 question (made-up rule)
print("\n" + "=" * 60)
print("Test 2: What does rule FIN-099 say?")
print("=" * 60)

message2 = {
    "text": "What does rule FIN-099 say?",
    "history": [],
    "image": None,
    "image_mime": None
}

response2 = handler.handle(message2, asker)

print(f"Reply: {response2['reply'][:200]}...")
print(f"\nCitations: {response2.get('citations', [])}")
print(f"Confidence: {response2.get('confidence', {})}")

print("\n" + "=" * 60)
print("Summary:")
print("=" * 60)
print(f"Test 1 - FIN-001 cited: {'FIN-001' in [c['id'] for c in response.get('citations', [])]}")
print(f"Test 2 - FIN-099 NOT cited: {'FIN-099' not in [c.get('id', '') for c in response2.get('citations', [])]}")
