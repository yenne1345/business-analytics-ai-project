# AGENTS.md

Project: critic-pair analysis of jlh/uci-shopper (Online Shoppers Purchasing Intention). Outcome: Revenue (purchase yes/no).
Before any task, read plan.md and data/README.md. Use only data/README.md for what columns mean; never guess.

## Layout

```
my-analysis/
├── AGENTS.md          standing instructions for the agent
├── plan.md            my question, my theory, and the test the agent will run
├── data/raw/          the dataset exactly as given; never edited
├── data/derived/      everything the code makes from the raw data
├── data/README.md     every column, what it means, its units
├── src/               the code the agent writes, numbered in the order it runs
├── results/           every table and figure, each made by one script
├── mistakes.md        where the agent went wrong, and how I found out
└── (existing files: pyproject.toml, uv.lock, .venv, .git; do not touch)
```

Create files only inside my-analysis/ and only what I ask for.

## Rules

1. Never modify, rename, move or delete anything in data/raw/.
2. After every filter, merge or drop, print the number of rows and the reason.
3. Every number in a write-up comes from a file in results/; name the script that made it. One script per result.
4. Follow plan.md. Ask before changing anything in it, and list every analysis choice you make.
5. Fix random seeds, and log the prompt, output and model name of every model call.
6. No causal claims unless the design supports them. Describe results as associations. Say "I am not sure" when you are not.
7. Never report accuracy alone. Give the share of Revenue=True and compare with always predicting "no purchase".
8. Do not use PageValues as a predictor without my approval; explain whether it leaks the outcome.
9. If you make a mistake, or I catch one, propose an entry for mistakes.md and wait for my approval. Do not edit mistakes.md or plan.md on your own.
