password = input("Enter a password: ")
score = 0

if len(password) >= 8:
    print("Length: OK")
    score = score + 1
else:
    print("Length: too short")

has_digit = False
for char in password:
    if char.isdigit():
        has_digit = True

if has_digit:
    print("Digit: OK")
    score = score + 1
else:
    print("Digit: missing")

has_upper = False
for char in password:
    if char.isupper():
        has_upper = True

if has_upper:
    print("Uppercase: OK")
    score = score + 1
else:
    print("Uppercase: missing")
print(f"Score: {score} out of 3")

