import hashlib

words = ["password", "hello", "admin", "letmein"]
target = "8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918"

found = False
for word in words:
    hashed = hashlib.sha256(word.encode()).hexdigest()
    if hashed == target:
        print(f"Found it! The password is: {word}")
        found = True

if not found:
    print("Not found in the word list")
