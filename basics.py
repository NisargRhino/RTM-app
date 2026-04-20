# Python Basics - A beginner-friendly script

# --- Variables & Data Types ---
name = "Alice"
age = 25
height = 5.6
is_student = True

print("Name:", name)
print("Age:", age)
print("Height:", height)
print("Is student:", is_student)

# --- String Formatting ---
print(f"\nHello, {name}! You are {age} years old.")

# --- User Input ---
user_name = input("\nWhat is your name? ")
print(f"Nice to meet you, {user_name}!")

# --- Lists ---
fruits = ["apple", "banana", "cherry"]
print("\nFruits:", fruits)
fruits.append("mango")
print("After adding mango:", fruits)

# --- Loops ---
print("\nAll fruits:")
for fruit in fruits:
    print(" -", fruit)

# --- Conditionals ---
number = int(input("\nEnter a number: "))
if number > 0:
    print("Positive number")
elif number < 0:
    print("Negative number")
else:
    print("Zero")

# --- Functions ---
def add(a, b):
    return a + b

result = add(3, 7)
print(f"\n3 + 7 = {result}")

# --- Dictionaries ---
person = {
    "name": "Bob",
    "age": 30,
    "city": "New York"
}
print("\nPerson info:")
for key, value in person.items():
    print(f"  {key}: {value}")
