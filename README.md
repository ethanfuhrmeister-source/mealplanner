# Meal planner

A weekly meal planner that plans around a budget and allergies, compares grocery prices at nearby stores, and fills an Instacart cart. It has two parts:

- **`index.html`**: the planner page, published as the "Weekly meal planner" Claude artifact.
- **`budget-meal-planner/`**: the Claude skill that plans a week in chat with real store prices.

## The planner page (`index.html`)

- **Plan a new week.** Enter a zip code, a weekly budget, how many meals, and any allergies. Claude plans the meals, works in your favorites, and keeps every dish clear of the allergens you list.
- **Budget meter.** Shows the week's total against your budget.
- **Where to shop.** Compares prices across nearby stores, with sources and notes on how the prices were found.
- **Cooking instructions.** Step by step for each night, with steps you can tick off.
- **Shopping list.** Check items off as you shop, or copy the list.
- **Add to Instacart.** Sends every item you haven't ticked off to your Instacart cart. Instacart picks the closest match, and its prices and fees are usually higher than in-store prices.
- **Favorites.** Save meals you like so future plans include them.
- **Print the week.** After you shop, save a one-page menu with no dates (like a restaurant menu) and a recipe book with every recipe, the cook order and a safe-temperature table. Each saves as a letter-size file; open it and press "Print or save as PDF". (Claude's artifact frame blocks the print window, so the page saves a file instead. Opened outside Claude, the buttons print directly.)

The page is a single self-contained file built for the Claude artifact runtime (`window.claude`). It uses `sample` to ask Claude to plan the week, `mcp` for the Instacart connector, `db` and `user` to save plans and favorites, and `downloads` for the printout files. The current plan, the form and favorites are also kept in the browser's `localStorage`. Outside the artifact runtime the page still opens and prints, but planning and Instacart need the runtime and an Instacart connection.

## The skill (`budget-meal-planner/`)

For a plan built on this week's real sale prices, use the skill in a Claude chat.

1. It takes a zip code, meal count, number of people, budget and allergies or restrictions, and asks for anything missing. It checks Publix, Trader Joe's, Lidl and Walmart by default and labels every price with its source or "est.".
2. It builds a menu around sales and shared ingredients, treating allergies as hard rules, and writes full recipes with safe temperatures.
3. `scripts/price_list.py` totals each store and finds the cheapest single store or the best mix of stores against the budget.
4. After shopping, `scripts/printouts.py` makes `Menu.pdf` (dateless, one page) and `Recipes.pdf` (cook order, safe temperatures, every recipe), both letter size.

`references/` holds the allergen, store, price and cooking-instruction guides the skill reads, and `evals/` holds four test cases.

To install it, zip the `budget-meal-planner` folder and upload it under Settings → Capabilities → Skills on claude.ai.

## History

The planner and the skill were built in a Claude session on Dec 10–11, 2026 but were never committed anywhere: the skill was sent as a `.skill` file and the page lived only as an artifact. This repo was assembled on Dec 12, 2026 from the live artifact and from that session's record.
