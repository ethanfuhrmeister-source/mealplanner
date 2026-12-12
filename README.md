# Meal planner

A weekly meal planner that plans around a budget and allergies, compares grocery prices at nearby stores, and fills an Instacart cart.

## What it does

- **Plan a new week.** Enter a zip code, a weekly budget, how many meals, and any allergies. Claude plans the meals, works in your favorites, and keeps every dish clear of the allergens you list.
- **Budget meter.** Shows the week's total against your budget.
- **Where to shop.** Compares prices across nearby stores, with sources and notes on how the prices were found.
- **Cooking instructions.** Step by step for each night, with steps you can tick off.
- **Shopping list.** Check items off as you shop, or copy the list.
- **Add to Instacart.** Sends every item you haven't ticked off to your Instacart cart. Instacart picks the closest match, and its prices and fees are usually higher than in-store prices.
- **Favorites.** Save meals you like so future plans include them.

## How it runs

`index.html` is a single, self-contained page built as a Claude artifact. It uses the Claude artifact runtime (`window.claude`) for:

- `sample`: asking Claude to plan the week,
- `mcp`: the Instacart connector, to build the cart,
- `db` and `user`: saving plans and favorites.

Your current plan, the form and favorites are also kept in the browser's `localStorage` (`mealplanner.v1`, `mealplanner.form`).

Outside the Claude artifact runtime the page still opens, but planning and Instacart need the runtime and an Instacart connection.

The live copy is the "Weekly meal planner" artifact in Ethan's Claude account.

## History

This used to live in the `payne` repository, which has since been deleted. This repo was rebuilt on 2026-12-12 from the live artifact, which is the latest version of the planner.
