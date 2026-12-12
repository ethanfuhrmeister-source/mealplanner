# Store guide: Publix, Trader Joe's, Lidl, Walmart

These four are the default stores to check. Each prices and discounts things
differently, so the way to find a real price differs too. Read the section for
each store you're pricing. Store policies change; if something you find this
session contradicts this guide, trust what you found and say so.

## Contents
- Which stores to check
- Publix
- Trader Joe's
- Lidl
- Walmart
- When a page blocks you
- Comparing them fairly

---

## Which stores to check

1. Search for each of the four near the zip (e.g. "Publix near 30309",
   "Lidl near 27106"). Keep the ones with a location roughly 15 minutes'
   drive (about 10 miles) or closer, and note the address.
2. If the person named other stores, or said they won't go to one of these,
   follow that instead.
3. If fewer than two of the four are nearby, add the nearest other low-cost
   chain (Aldi, Food Lion, Kroger, H-E-B, WinCo, etc.) so there's still a
   real comparison, and say why it was added.
4. Tell the person which of the four have no nearby location, so they know
   it was checked and not forgotten.

Rough footprint (verify with a search, don't rely on it): Publix is in the
Southeast (FL, GA, AL, SC, NC, TN, VA, KY). Lidl is mostly East Coast (from
GA up to NY/NJ). Trader Joe's is in most metro areas but sparse in rural
ones. Walmart is nearly everywhere; a "Neighborhood Market" is its smaller
grocery store with the same prices.

---

## Publix

**How it discounts:** a weekly ad, mostly built on **BOGO** (buy one, get one
free) deals, plus weekly meat and produce specials and digital coupons. Regular
shelf prices are on the high side, so a cheap Publix week is one planned around
BOGOs and the meat specials.

**Ad week:** Wednesday to Tuesday in most areas; Thursday to Wednesday in some
Florida areas. The ad says which.

**Where to find prices:**
- Official weekly ad: publix.com → Savings → Weekly Ad (choose a store).
- Coupon/deal blogs that list the full ad in text, often easier to read
  than the official flyer: iheartpublix.com, southernsavers.com.
- Digital coupons ("Publix digital coupons") stack with BOGOs; the person
  needs a free Club Publix account and must clip them in the app or online.
- **Don't use Instacart or delivery-app prices as shelf prices.** Publix
  delivery prices are often marked up above in-store prices.

**BOGO pricing:** in most Publix areas, buying one BOGO item rings up at half
price, so you don't have to buy two. Use **half the regular price** as the
price for one. If the plan uses both items (or the second freezes well),
note the second as a bonus.
Some Florida stores may handle BOGOs differently; if the ad or a local source
says you must buy two, use the full price for one.

**Good for:** BOGO pantry items (pasta, sauces, rice mixes, cereal, frozen
vegetables), meat when it's the weekly special, Publix store brand,
GreenWise for organic. **Watch out for:** regular meat and produce prices
when they aren't on sale.

---

## Trader Joe's

**How it discounts:** it doesn't. There's **no weekly sale ad, no coupons and
no loyalty card**. Prices are steady and change rarely, so last month's price
is usually still right. "Price drops" are occasional and permanent.

**Where to find prices:**
- traderjoes.com product pages show prices for many items, noting prices may
  vary by region. Search "site:traderjoes.com [item]".
- Recent price lists, shopping-haul posts and fan sites can fill gaps; label
  them `est.` unless they're dated within the last month or two.
- The "Fearless Flyer" is a newsletter about products, not a sale ad.

**Quirks that matter for planning:**
- Most produce is sold **by the package or by each**, not by the pound
  (e.g. bananas are priced each, onions come in bags). Price what they'd
  actually buy, which may be more than a recipe needs.
- No online ordering or delivery, so the person has to go in.
- Shelf items are only Trader Joe's brand, and products come and go. Suggest
  a generic substitute in case an item has been discontinued.
- Strengths: frozen items (vegetables, rice, dumplings, ready meals),
  sauces, cheese, nuts, salad kits, bagged greens, inexpensive basics like
  bananas and eggs. Meat and big packages of staples are often cheaper
  elsewhere.
- Labels list allergens clearly in a "Contains" line, but many products
  share equipment. For severe allergies, mention cross-contact.

---

## Lidl

**How it discounts:** a weekly ad that **starts Wednesday**, plus digital
coupons in the **myLidl app** (some advertised prices need the app coupon).
Everyday prices are low, mostly store brands, similar to Aldi.

**Where to find prices:**
- lidl.com shows weekly specials and lets you pick a store; many product
  pages show that store's price, which is the best source.
- Deal blogs that cover Lidl's ad (southernsavers.com and similar).
- If a price needs the myLidl app, say so next to it.

**Good for:** produce, dairy, eggs, bread and bakery made in store,
store-brand pantry items, weekly meat deals. **Watch out for:** limited
brand-name selection; weekly "Lidl Surprises" non-food items aren't
relevant here.

---

## Walmart

**How it discounts:** **no weekly ad.** Prices change continuously; "Rollback"
tags mark temporary price cuts. The big lever is Great Value store brand and
larger value packs of meat.

**Where to find prices:**
- walmart.com or the app, **set to the specific store near the zip**. Prices
  differ from store to store, so a price shown for another store's location
  is an estimate.
- walmart.com often blocks automated page reading. If it does, search for
  the item with "walmart.com" in the query, since results sometimes show the
  price. Otherwise use `est.` and suggest the person check the app.
- Online and pickup prices usually match the shelf but aren't guaranteed to.

**Good for:** one-stop shopping, Great Value staples, meat value packs, frozen
vegetables, spices (Great Value jars are cheap). **Watch out for:** buying a
big value pack the plan can't use within a week. Only do it if the extra
freezes well, and note it as a bonus.

---

## When a page blocks you

Weekly-ad and store sites often refuse automated reading. Don't give up on
the store; work down this list:

1. The store's own product or weekly-ad page for the chosen location.
2. A search with the store name, item and "price" or "weekly ad" plus the
   current week's dates. Search result snippets often show prices.
3. Deal blogs that copy the ad into text (iheartpublix.com,
   southernsavers.com, and similar).
4. Fall back to `references/price-baseline.md`, adjusted for the store's
   tier, and label it `est.`

Say in the final plan which stores you couldn't get live prices for.

---

## Comparing them fairly

- Compare the **same amount of food**: if Trader Joe's only sells onions in
  a 3 lb bag, price the bag at every store.
- **BOGOs and bonus packs:** when a deal hands the person extra food the plan
  doesn't need (the free second item, a 4 lb value pack when 1.5 lb was
  needed), record its value as a bonus in the price-list file
  (`bonus_value`, see `scripts/price_list.py`). The store's total stays what
  they pay, and the bonus column shows what extra food comes home with it.
- A store whose prices are mostly `est.` can look cheapest by accident. If
  the cheapest store is mostly estimated and a nearby store with live prices
  is within a few dollars, say that the difference is within the margin of
  error.
