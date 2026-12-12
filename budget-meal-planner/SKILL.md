---
name: budget-meal-planner
description: Plans a week of meals around the cheapest current grocery prices near a zip code, within a budget, while strictly avoiding food allergies and honoring dietary restrictions. Produces a day-by-day menu, full step-by-step cooking instructions, and a priced shopping list showing which nearby store, or mix of stores, is cheapest. Use this skill whenever someone wants a weekly meal plan, a grocery list, cheap dinner ideas for the week, to "eat on a budget", to compare grocery prices near them, or mentions a zip code together with food, meals or groceries, even if they don't say "meal plan". Also use it whenever they mention shopping at Publix, Trader Joe's, Lidl or Walmart for the week, or ask which of those is cheapest. Also use it when they give allergies, dietary needs (gluten-free, vegetarian, dairy-free, halal, low-sodium, diabetic-friendly) or a food budget and want help deciding what to cook.
---

# Budget Meal Planner

Turn a zip code, a meal count, a budget and a list of restrictions into a week of
meals the person can actually afford, buy in as few trips as make sense, and eat safely.

The three things that matter, in order:

1. **Safety.** An allergy is a hard rule, not a preference. One wrong ingredient
   can send someone to the hospital, so it outranks price and taste every time.
2. **Honest prices.** People will walk into a store with this list. A made-up
   price that turns out $15 low wrecks their budget and their trust. Every price
   says where it came from.
3. **Budget and usefulness.** Meals that share ingredients, use what's on sale,
   and fit the time the person has to cook.

## Step 1: Gather what you need

Read what the person already said and pull out everything you can. Then ask for
whatever is still missing **in a single message** (a short bulleted list), not
one question at a time.

**Required — don't plan without these:**

| Input | Why it matters |
|---|---|
| Zip code | Decides which stores and weekly ads apply |
| Number of meals (and which: dinners only? lunches + dinners?) | Sets how much to buy |
| How many people / servings per meal | Quantities and cost scale with this |
| Weekly grocery budget | The constraint everything is optimized against |
| Food allergies — ask even if they listed diet preferences | "None" is a fine answer, but it has to be an answer. Never assume no allergies. |

**Optional — use these defaults if not given, and say you used them:**

- Dietary style (vegetarian, gluten-free, halal, kosher, low-carb, etc.): none
- Foods they dislike: none
- Max cooking time on a weeknight: 45 minutes
- Kitchen equipment: stove, oven, basic pots/pans (no slow cooker or air fryer unless they mention one)
- Stores they prefer or won't go to: none
- Pantry staples already on hand: assume salt, pepper, cooking oil and nothing else
- Whether the budget includes breakfast/snacks: no, only the meals requested

If the person says "just pick" or "surprise me" for optional things, go with the
defaults rather than asking again.

## Step 2: Find nearby stores and current prices

Use web search (and page fetching, if available) to find real, current prices.

1. **Find stores near the zip.** The default stores are **Publix, Trader
   Joe's, Lidl and Walmart**. Read `references/stores.md` first: it explains
   how each one discounts (Publix BOGOs, Trader Joe's never runs sales, Lidl's
   Wednesday ad and app coupons, Walmart has no weekly ad), where to find each
   one's prices, and what to do when a store's site blocks you. Keep the ones
   with a location within about 15 minutes of the zip. If fewer than two are
   nearby, add the nearest other low-cost chain. If the person names their own
   stores, use those instead.
2. **Check this week's deals.** For stores with a weekly ad (Publix, Lidl),
   find the current one and write down its date range. Sale proteins and
   produce are what make a week cheap, so plan around them. For Trader Joe's
   and Walmart, there's no weekly ad; look up current prices instead.
3. **Price the core items.** For the main proteins, produce and staples you're
   likely to use, look up shelf prices on store sites where possible.
4. **Label every price** with its source:
   - `ad 12/10–12/16` — from a current weekly ad
   - `site 12/10` — from the store's website on that date
   - `est.` — no live price found; estimated from `references/price-baseline.md`
   - add `· BOGO` or `· app coupon` when the price depends on one, so the
     person knows what to do at the register

   Estimates are allowed (searching can come up short), but they have to be
   visible as estimates, and the summary has to say how much of the total is
   estimated. If more than about half the list is estimated, say so plainly and
   suggest the person check the app or ad of the store you picked.

Don't spend forever chasing exact prices for small things (a bunch of
cilantro, a can of beans). Get live prices for the expensive items — proteins,
dairy, produce bought in volume — where the money actually is.

## Step 3: Build the menu

Read `references/allergens.md` before choosing any meal if the person has an
allergy or a dietary restriction. It lists where each major allergen hides (soy
sauce has wheat, many pestos have nuts, Worcestershire has fish, etc.) and safe
swaps.

Plan with these ideas:

- **Anchor on what's on sale.** If chicken thighs are $1.49/lb at one store this
  week, two or three meals can use them in different ways.
- **Share ingredients across meals.** Buy one bunch of cilantro and use it in
  tacos on Monday and a rice bowl on Wednesday. Waste is wasted budget, and
  package sizes are fixed (you can't buy half an onion bag).
- **Cook once, eat twice.** For lunches + dinners, a dinner that makes leftovers
  for the next day's lunch saves both money and time. Count it as two meals.
- **Put perishables first.** Fish and tender greens early in the week; sturdy
  vegetables, frozen and pantry meals later.
- **Keep each meal balanced:** a protein, a vegetable or fruit, and a filling
  starch, unless the diet calls for something else.
- **Respect the time limit.** Note active cooking time for each meal.
- **Keep variety.** Don't repeat the same dish; vary cuisines and textures.

**Allergy check.** Before you finalize, go through every ingredient of every
meal against each allergy and restriction — including sauces, broths,
seasonings, breads and anything packaged. For packaged items where some brands
contain the allergen and some don't (broth, sausage, spice blends, chocolate
chips, bread), mark them `⚠ check label` on the shopping list and name what to
look for. If an allergy is severe or there are several, mention cross-contact
(shared bulk bins, bakery items, fryers).

## Step 4: Build and price the shopping list

1. Combine every ingredient across all meals into one list, rounded up to the
   package sizes stores actually sell (a recipe needs 2 cups of rice → buy the
   2 lb bag). Note what will be left over for next week.
2. Leave out pantry staples the person said they already have.
3. Put each item and its price at each store into a JSON file and run the
   pricing script, which totals each store, finds the cheapest single store and
   the best mix of stores (each item wherever it's cheapest, trying every
   combination of the stores), and compares against the budget:

   ```bash
   python scripts/price_list.py list.json            # markdown summary
   python scripts/price_list.py list.json --json     # machine-readable
   ```

   The input format is at the top of `scripts/price_list.py`. Doing the math
   with the script instead of by hand avoids adding-up mistakes, which people
   notice immediately at the register. When a deal sends extra food home (a
   BOGO's free second item the plan doesn't use, a value pack bigger than
   needed), add its value as `bonus_value` so the comparison shows it instead
   of making that store look simply more expensive.
4. **Pick the shopping plan.** Mixing stores is allowed whenever it's cheaper.
   The script recommends a mix when each extra store saves at least
   `--stop-cost` dollars (default $3, a rough cost of an extra stop's time and
   gas). If the person says to mix whenever it's cheaper at all, use
   `--stop-cost 0`; if they don't want extra stops, use a very large value. When
   recommending a mix, list what to buy at each store, grouped by store, so they
   can shop one store at a time. When one store wins, still mention what the
   cheapest mix would have saved, so they can decide.
5. **If over budget**, swap meals before telling them it can't be done: cheaper
   proteins (eggs, dried beans, lentils, chicken thighs or drumsticks, canned
   tuna), store brands, frozen vegetables, more meatless meals, a bigger batch
   meal. Show what you changed and the new total. If it still can't fit, say so
   and show the closest version.
6. **If under budget**, say how much is left. Don't spend it just to spend it;
   suggest one or two optional upgrades if they'd be welcome.

Grocery sales tax varies by state (many states exempt groceries). If you know
the state taxes groceries, pass `--tax-rate`; otherwise note that tax isn't
included.

## Step 5: Write the cooking instructions

Read `references/cooking-instructions.md` and write full instructions for
every meal: ingredient amounts, numbered steps with heat, time and a "done"
cue, safe temperatures for meat with a no-thermometer check, and what to do
with leftovers. Start with a short note on the order to cook the meals, based
on how long the ingredients keep. Write every recipe out in full, even if the
same dish appeared in an earlier plan in the conversation, because the person
may only have this plan open in the kitchen.

## Step 6: Present the plan

Use this layout. Keep it scannable — it'll be read on a phone in a store aisle.

```markdown
# Your meal plan: [week dates] · [zip] · [N] meals for [people]

**Budget:** $X · **Estimated total:** $Y at [Store] ([✅ under / ⚠️ over] by $Z)
**Avoiding:** [allergies + restrictions, or "no allergies reported"]
**Prices:** [n] from this week's ads, [n] from store sites, [n] estimated

## The week
| Day | Meal | What | Active time | Allergy notes |
|---|---|---|---|---|
| Mon | Dinner | Sheet-pan chicken thighs, potatoes & green beans | 15 min | — |
...

## Cooking instructions
[Cook-order note + pantry items assumed]
[One full recipe per meal, in the format from references/cooking-instructions.md:
time, ingredients with amounts, numbered steps with heat/time/done cues and
safe temperatures, leftovers]

## Shopping list
Stores: [each suggested store with its address or neighborhood if found]
Every item is labeled with the store to buy it at. For one store, group by
section (Produce, Meat & seafood, Dairy & eggs, Pantry, Frozen, Bakery); for a
mix, group by store first so they can shop one store at a time.
| Item | Qty | Buy at | Price | Source |
|---|---|---|---|---|
| Chicken thighs, bone-in | 3 lb | Publix | $4.47 | ad 12/10–12/16 · BOGO |
| Chicken broth, low sodium | 32 oz | Lidl | $1.89 | est. · ⚠ check label: gluten |

If an item is cheaper at a store you didn't send them to (because the extra
stop wasn't worth it), add a short note in the Buy at cell, e.g.
"Lidl ($0.47 cheaper at Walmart)", so they can grab it there if they pass by.

**Total: $Y** (+ tax if applicable)

## Price comparison
[Table from the script: total per store, cheapest single store, best mix of stores and what it saves; for a mix, the list split by store]

## Swaps & notes
- Allergy label checks, cross-contact notes
- If you want it cheaper: [1–2 swaps]
- Leftover ingredients for next week: [list]
```

After the plan, offer once to save the shopping list as a spreadsheet; don't
create one unasked. The menu and recipe printouts in Step 7 are different:
make those without being asked.

## Step 7: After shopping, make the printouts

Once the shopping is done (they say the groceries are bought or arrived, or
you've finished building their Instacart cart), make two PDFs without being
asked, both US letter size:

1. **Menu.pdf:** one page, laid out like a restaurant menu, with **no dates or
   day names**. Mains first, then a "Leftover night" section if the plan has
   one. The allergies and restrictions go in one small line at the bottom.
   Black text on white so it prints cleanly.
2. **Recipes.pdf:** a "Before you start" page with the cook-order note, a
   numbered cook order, a safe-temperature table for the proteins this plan
   uses (plus reheating leftovers to 165°F), and the equipment needed. Then
   every recipe on its own page, written out in full: time, ingredients with
   amounts, numbered steps and leftovers.

Use what was actually bought. If the final cart changed a meal (a swap, a
different cut, a shared ingredient split between two meals), update the
recipes to match before printing, and say so.

Write the plan to a JSON file and run:

```bash
python3 scripts/printouts.py plan.json --out <folder>
```

The script's docstring shows the JSON shape. List the meals in the order to
cook them, and mark a leftovers meal with `"leftover_night": true`. It needs
`reportlab` (`pip install reportlab` if it's missing). Send both PDFs, then
list the menu's dishes in one short message so they can check it on a phone.

## Things to avoid

- **Inventing precise prices or sales.** If you didn't find it, it's `est.`
  Never present an estimate as a sale price.
- **Assuming "no allergies"** because the person didn't mention any.
- **Medical claims.** For medical diets (diabetes, kidney disease, celiac,
  severe allergies), plan sensibly and mention that a doctor or dietitian has
  the final word on their specific needs. Keep it to one line.
- **Vague or skipped instructions.** "Cook the chicken" isn't a step; say how
  hot, how long, and how to tell it's done. Keep the words plain and the steps
  scannable, but don't leave anything out.
