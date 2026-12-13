# Urban Company discovery engine: labelling codebook (v1)

Read one customer record (review, post, complaint or comment summary) and answer every field below.
Label only what the text says. If the text does not say it, use the "none / unclear" option. Never guess
city, household, category or repeat behaviour from tone or reviewer name.

Output one line per record, fields separated by `|`:

`id|stage|step|trigger|turned_to|repeat|themes|fix|reason`

## stage: where in the journey the record is mainly about
- `PRE`: before booking (finding, comparing, pricing, deciding)
- `DUR`: the visit itself (arrival, work, conduct)
- `AFT`: after the job (result holding up, warranty, refund, support, follow-up)
- `NXT`: the next time a need came up (rebooking, choosing again, switching)
- `GEN`: the platform or company in general, no single stage
- `UNK`: too short or unclear

## step: which step of "books again within 90 days" the main issue or signal affects
- `NEED`: whether the home needs another service at all (timing, awareness, planning)
- `RECALL`: whether the customer thinks of Urban Company when the need comes up
- `CHOOSE`: whether they pick Urban Company over a known technician, local provider or competitor (trust, price perception, value)
- `BOOK`: whether they can book (slots, availability, app, cancellations before the visit)
- `DELIVER`: whether the visit is done well (quality, conduct, scope, damage)
- `AFTER`: what happens after completion (warranty, refund, support, resolution)
- `NONE`: no link to rebooking can be read (for example "good" or "worst")

## trigger: what made the need arise (only if stated)
- `BRK`: sudden breakdown or failure
- `GRAD`: problem getting worse over time
- `ROUT`: routine or scheduled upkeep
- `EVENT`: occasion, guests, festival, moving home
- `-`: not stated

## turned_to: who or what they used, or considered, apart from or instead of the booking described (only if stated)
- `UC`, `PREV` (a professional they used before, including asking for the same UC professional), `LOCAL` (local technician or shop),
  `SOC` (society or building staff), `FAM` (family, friends, neighbours, WhatsApp or community groups), `BRAND` (brand service centre),
  `COMP` (a named or unnamed competitor app), `DIY`, `-` (not stated). Several allowed, comma-separated.

## repeat: what the record says about using Urban Company again
- `RET`: says they have used it repeatedly or are a regular
- `WILL`: says they will use it again or recommends it
- `LEFT`: says they stopped, switched, uninstalled or will not use it again
- `NONE`: nothing stated

## themes: up to 3, from the workbook's 12-theme list (codes)
`quality` service quality / outcome, `conduct` professional skill / conduct / trust, `booking` booking reliability / availability,
`support` customer support / complaint resolution, `pricing` pricing / fees / transparency, `refund` payment / refund,
`app` app / UX / technical issue, `scope` service scope / expectation mismatch, `warranty` warranty / after-sales,
`damage` safety / property damage, `native` Native product / product issue, `value` value / convenience / loyalty.
Use `unclear` if none applies.

## fix: could a customer-side product change address the main issue?
Customer-side means information, expectations, reminders, rebooking a preferred professional, discovering other services,
post-service follow-up or easier support access, without discounts, coupons, memberships, price changes or changes to how
professionals are paid or managed.
- `Y`: yes, mainly
- `P`: partly
- `N`: no, it needs pricing, professional-management or operational changes
- `-`: no issue stated (positive or unclear record)

## reason: the main reason or signal, in 10 words or fewer, in plain words
