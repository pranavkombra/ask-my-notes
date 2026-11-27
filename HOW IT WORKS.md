# How It Works

## What is it?

Ask My Notes is a mini search tool. You ask a question, and it finds the note that shares the most important words with it.

Think of a librarian: you ask something, they pick the most useful page, and hand it to an expert to answer. This program is the librarian. The expert (an AI model) is not connected yet.

## One question, step by step

Question: **"What is overfitting?"**

### 1. Split into words
Common words ("what", "is") are removed.

```text
["overfitting"]
```

### 2. Give each word a weight
A word found in fewer notes gets a higher weight.

```text
weight = log(total notes / notes containing the word) + 1
```

"overfitting" is in 1 of 6 notes: `log(6 / 1) + 1 = 2.79`

"model" is in 2 of 6 notes: `log(6 / 2) + 1 = 2.10`

### 3. Turn text into numbers
Each word's value is its count multiplied by its weight.

```text
Question: {overfitting: 2.79}
Note:     {overfitting: 2.79, model: 2.10, data: 5.58, ...}
```

"data" appears twice in that note, so its value is doubled.

### 4. Compare
**Cosine similarity** checks how closely the two sets of numbers point the same way.

```text
score = (shared values multiplied and added) / (question length x note length)
```

Here, "length" means: square every value, add them, and take the square root.

### 5. Pick the best
Every note gets a score. The overfitting note scores **0.31**. The others share no words with the question, so they score 0 and are left out.

### 6. Build the prompt
The program puts the best note and your question together, with an instruction to answer only from that note.

## Why is the score only 0.31?

The note contains many words that are not in the question. A score does not mean "31% correct". It is only used to rank notes.

## Check yourself

1. Why are words like "the" removed?
2. Which gets a higher weight: a rare word or a common one?
3. Why would "car" fail to find a note about an "automobile"?
