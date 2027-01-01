# Whole of Life (UK): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 5 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.3s | `title` | Whole of life insurance has no end date: it pays out whenever death comes. Here is how it works in the UK, and how lifelib models it. |
| 10.2–30.7s | `forms` | It comes in two forms. The first is underwritten: you answer questions about your health, and the insurer may say no. The second is the over-fifties plan: no health questions, and everyone is accepted. Its buyers are older, too, so it costs more: in our two examples, seventy-two pounds a year for each thousand of cover, against eight. |
| 32.0–45.8s | `plan` | Take an over-fifties plan, for a woman of seventy. She pays thirty pounds a month, and when she dies, it pays five thousand. Neither amount ever changes. At ninety, her premiums stop, but the cover goes on, for life. |
| 46.7–63.2s | `first` | Accepting everyone means accepting some who are already very ill. So the first year is different. If she dies of an illness in those twelve months, the plan only gives her premiums back. If it is an accident, it pays in full, from day one. After that, every death does. |
| 64.2–82.4s | `tipping` | Meanwhile, the premiums add up. After thirteen years and eleven months, she has paid in more than the plan will pay out. This is the tipping point. If she dies before it, her family gets more than she paid. After it, they get less. And if she stops paying, she gets nothing back: there is no cash-in value. |
| 83.9–102.3s | `model` | Now, the model. WOL_UK_S is built with modelx, and it has two spaces. Data reads three input files, once. Projection takes a policy number, and projects that policy, month by month. Both forms share the same formulas, but each has its own death rates and lapse rates. |
| 103.2–126.0s | `month` | Every month runs in the same order. Take the last one of the first year. The premium comes in. Running costs and commission go out. Then the deaths. The model takes three in a hundred to be accidents, which pay five thousand pounds. For the rest, the premiums go back: three hundred and sixty. On average, a death costs four hundred and ninety-nine. Last come the lapses, and they cost nothing. |
| 127.0–139.6s | `jump` | One month later, the first year is over, and every death pays in full. For each plan sold, the expected claims jump from ninety-one pence to ten pounds. That is eleven times as much, in a single step. |
| 140.5–154.3s | `repeat` | And so it goes, month after month. At ninety, the premiums stop, and so do the lapses: there is nothing left to stop paying. But the cover runs on, and so does the model, for six hundred months, up to age a hundred and twenty. |
| 155.2–159.1s | `thousand` | Let's follow a thousand of these plans, all sold on the same day. |
| 161.5–177.9s | `fates` | Four hundred and thirty lapse, and get nothing. Twenty-three people die in the first year. Three hundred and twenty die later, but before the tipping point, so their families get more than was paid in. And two hundred and twenty-seven die after it, having paid in more than their families get. |
| 178.9–193.2s | `cash` | Now the insurer's cash flows. After the first year, claims hold steady, while the premiums shrink, as people die or lapse. For ten years, more comes in than goes out. Then it turns. And by the end, the plan just about breaks even. |
| 194.2–211.2s | `lapse` | But that rests on the lapses: each one ends a promise, for nothing. One insurer has a softer rule. Whoever stops late in the plan keeps part of the cover. In the model, that costs the insurer almost four hundred pounds a plan. And if nobody lapsed at all, it would be more than nine hundred. |
| 212.9–233.2s | `under` | The underwritten policy runs on the same formulas. A man of forty pays a hundred and one pounds a month, for a hundred and fifty thousand pounds of cover. On average, the premiums come in after nineteen years, and the claims go out after forty. So the insurer pays out almost twice what it takes in, and counts on interest for the rest. |
| 235.1–241.8s | `end` | Whole of life, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

The over-50s plan on screen is model point 1: a woman of 70, non-smoker, £5,000 for £30 a month, premiums to 90. Its premium, its cover and its tipping point, 13 years and 11 months, are those of the example in the FCA's market study of pure protection (MS24/1, interim report, Annex 2, January 2026). The underwritten policy is point 5: a man of 40, non-smoker, £150,000 for £101.25 a month, which uklib sets from the average in the same annex, £8.10 for each £1,000 of cover.

The softer rule in the results is point 3. The plan that nobody lets lapse is not a run that uklib ships: it is point 1 in a temporary copy of the model whose lapse rates are zero. uklib does not discount its cash flows: the interest of about 3.6% a year that would close the gap of the underwritten policy is worked out by `data.py`.

The thousand plans are the model's expected lapses and deaths, in whole numbers.

`WOL_UK_S` is spoken "W O L, U K S", and "uklib" is spoken "U K lib".

Figures: `WOL_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
