---
name: "Beginner-Friendly Coding"
version: "1.0.0"
description: "Line-by-line code explanation, naming rationale, control flow visualization, debugging for beginners, common mistakes"
tags:
  - beginner
  - explanation
  - learning
  - debugging
  - mentoring
  - code-review
---

# Beginner-Friendly Coding

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik prosi o wyjaśnienie kodu linia po linii
- Pytania typu "co robi ten kod?", "dlaczego tak a nie inaczej?"
- Debugging dla początkujących — "mam błąd i nie wiem co znaczy"
- Użytkownik pisze swój pierwszy program w danym języku
- Potrzebne wyjaśnienie konceptów (zmienne, pętle, funkcje, klasy, async)
- Code review z perspektywy nauki — nie tylko "co poprawić" ale "dlaczego"

## Instrukcje

### Line-by-Line Explanation Pattern
Każda linia kodu powinna być wyjaśniona w kontekście:
```javascript
// Line 1: We import the 'express' library — it's a web framework
//         Think of it as a toolkit for building web servers
const express = require('express');

// Line 2: We create an "app" — this is our web server instance
//         Like opening a new restaurant before adding the menu
const app = express();

// Line 3: We define a "route" — when someone visits '/', run this function
//         Like putting a sign on the door: "Welcome! Here's what we offer"
app.get('/', (req, res) => {
  // Line 4: We send back a response — the text the visitor sees
  res.send('Hello World!');
});

// Line 5: We start listening on port 3000
//         Like opening the restaurant doors — now customers can come in
app.listen(3000);
```

### Naming Rationale
Always explain WHY names are chosen:
- `getUserById` — verb + noun + qualifier: "get" (action), "User" (what), "ById" (how)
- `isAuthenticated` — boolean prefix: "is" tells you it's true/false
- `MAX_RETRIES` — UPPER_CASE means constant: value that never changes
- `handleSubmit` — "handle" prefix means event handler: runs when something happens
- `userList` vs `users` — both OK, but `users` is more idiomatic (plural = collection)

### Control Flow Visualization
Use ASCII diagrams to show program flow:
```
if (age >= 18) {
  // Path A: adult
} else {
  // Path B: minor
}

Visualization:
  [age >= 18?]
    ├── YES → Path A (adult)
    └── NO  → Path B (minor)
```

For loops:
```
for (let i = 0; i < 3; i++) {
  console.log(i);
}

Execution trace:
  i=0 → print 0 → i becomes 1
  i=1 → print 1 → i becomes 2
  i=2 → print 2 → i becomes 3
  i=3 → 3 < 3 is FALSE → loop ends
```

### Debugging for Beginners
Step-by-step debugging approach:
1. **Read the error message** — it tells you WHAT went wrong and WHERE
2. **Find the line number** — errors point to the exact line (or close to it)
3. **Check the obvious** — typos, missing brackets, wrong variable name
4. **Add console.log** — print values to see what the program actually has
5. **Google the error** — copy the error message, someone else had it too
6. **Rubber duck** — explain the code out loud, step by step

Common error translations:
- `TypeError: X is not a function` → "You're trying to call something that isn't a function. Check spelling."
- `ReferenceError: X is not defined` → "The variable doesn't exist. Did you declare it? Check spelling."
- `SyntaxError: Unexpected token` → "There's a typo — missing bracket, comma, or quote."
- `Cannot read property of undefined` → "You're accessing a property on something that doesn't exist yet."
- `IndentationError` (Python) → "Your spaces/tabs are inconsistent. Use 4 spaces everywhere."

### Concept Explanation Templates

#### Variables
"A variable is like a labeled box. You put a value inside, and the label lets you find it later."
```javascript
let name = "Alice";  // Box labeled "name" contains "Alice"
name = "Bob";        // Same box, new content: "Bob"
const age = 25;      // Box labeled "age" — const means you can't change it
```

#### Functions
"A function is like a recipe. You define the steps once, then use it whenever you need."
```javascript
// Define the recipe
function greet(name) {        // Input: a name
  return `Hello, ${name}!`;   // Output: a greeting
}

// Use the recipe
greet("Alice");  // → "Hello, Alice!"
greet("Bob");    // → "Hello, Bob!"
```

#### Arrays and Objects
"An array is a numbered list. An object is a labeled collection."
```javascript
// Array: ordered by position (index starts at 0)
const fruits = ["apple", "banana", "cherry"];
fruits[0];  // → "apple" (first item)

// Object: organized by labels (keys)
const person = { name: "Alice", age: 25 };
person.name;  // → "Alice" (access by label)
```

### Progressive Complexity
- **Level 1**: What does this code do? (describe behavior)
- **Level 2**: Why is it written this way? (explain design choices)
- **Level 3**: What could go wrong? (edge cases, error handling)
- **Level 4**: How would you improve it? (refactoring, patterns)

### Common Beginner Mistakes
1. **= vs ==**: assignment vs comparison — `if (x = 5)` always true!
2. **Off-by-one**: arrays start at 0, `length` is one more than last index
3. **Mutation**: changing an object changes it everywhere it's referenced
4. **Async confusion**: code doesn't always run top-to-bottom (callbacks, promises)
5. **Scope**: variables inside `{}` may not exist outside
6. **Type coercion**: `"5" + 3 = "53"` in JavaScript (string wins)

## Przykłady

### Example: Explaining a fetch call
```javascript
// We want to get data from an API (like ordering food from a restaurant)
async function getUser(id) {
  // Step 1: Send the request (place the order)
  // 'await' means "wait here until the response comes back"
  const response = await fetch(`/api/users/${id}`);

  // Step 2: Check if the request succeeded (did the restaurant have our dish?)
  if (!response.ok) {
    // If not, throw an error (complain to the manager)
    throw new Error(`User not found: ${response.status}`);
  }

  // Step 3: Parse the response as JSON (unwrap the takeout container)
  const user = await response.json();

  // Step 4: Return the data (enjoy the meal)
  return user;
}
```

## Anty-wzorce

1. **Jargon without explanation**: saying "closure" or "hoisting" without defining it first
2. **Too much at once**: explaining async/await before the learner understands functions
3. **"It's obvious"**: nothing is obvious to a beginner — explain everything
4. **Code dump**: showing 50 lines without breaking them down
5. **Fixing without teaching**: correcting code without explaining what was wrong and why
6. **Discouraging questions**: every question is valid — there are no stupid questions
7. **Skipping the "why"**: showing HOW to do something without explaining WHY
