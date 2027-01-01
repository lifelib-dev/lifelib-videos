# Children's Insurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 24 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.2s | `title` | In Korea, parents often insure a child before it is born, and the cover can last a hundred years. Here is how it works, and how lifelib models it. |
| 11.1–32.3s | `product` | Take a baby who is due in five months. For about thirty thousand won a month, the parents buy a bundle of covers. Forty thousand won for each day in hospital. Four hundred thousand for a broken bone. Ten million for cancer. Up to a hundred million, if an accident leaves a lasting disability. Even the damage the child does to others is covered. |
| 34.0–49.6s | `birth` | The premiums start at once, but the cover starts at birth. If the pregnancy is lost, the contract is void, and every premium is paid back. For the first year, there is extra cover for a newborn: for being born too early, say, or for days in an incubator. |
| 51.1–60.7s | `hundred` | The parents pay for twenty years. Then the cover goes on for eighty more, with nothing left to pay. So for most of its life, this child's policy covers a grown-up. |
| 62.3–75.4s | `waiver` | And if the parent who pays dies, or is severely disabled? The premiums stop, and the child's cover goes on. The same is true if the child falls seriously ill. So this policy depends on two lives. |
| 76.7–97.1s | `savings` | One thing is missing: a death benefit. By law, a policy like this can't insure the death of a child under fifteen. So on a death, it pays out its savings instead. A family that gives up the policy gets them too, less a charge in the early years. After about thirty years, that's more than they paid in. At a hundred, nothing is left. |
| 98.7–111.7s | `model` | Now, the model. Child_KR_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 112.7–129.3s | `clocks` | It keeps two clocks. One is the contract's. It starts at signing, and it counts the premiums. The other is the child's. It starts at birth, and it sets the risks. From then on, the two stay five months apart. When the contract turns a hundred, the child is still ninety-nine. |
| 130.7–151.9s | `rates` | Each risk has its own curve. Broken bones are common at ten, and again in old age. A newborn spends two and a half days a year in hospital, a ten-year-old half a day, and an eighty-year-old, eleven. And cancer is two hundred and forty times as likely at eighty as at ten. Almost all these rates are stand-ins, for you to replace with your own. |
| 153.5–177.2s | `month` | Every month runs in the same order. Take the month of the birth. The premium comes in, and the cover switches on. Then each chance is multiplied by its amount. The extra cover for newborns comes to fifty-one thousand won, hospital days to seven and a half thousand, and the rest to about a thousand. Costs come off, and a few policies end. In this month, twice as much goes out as comes in. |
| 179.1–187.4s | `repeat` | The next month starts from there. And so it goes, for twelve hundred months: two hundred and forty with a premium, and nine hundred and sixty without. |
| 188.4–206.4s | `thousand` | Now follow a thousand policies, all sold on the same day. Five are void before the birth. Five hundred and ten are given up, a hundred and fifty of them in the first five years. Four hundred and sixty-nine end with a death, most of them after eighty. And sixteen reach the very last day. |
| 208.0–227.0s | `cash` | Out come the insurer's cash flows. For each policy sold, five and a half million won comes in, all of it in the first twenty years. Over the hundred, eighteen and a half million goes out. About a third of that is savings, paid back. Hospital days take over a quarter. And two thirds of the benefits come after sixty. |
| 228.8–250.6s | `interest` | How can that work? The early money earns interest, for decades. The model stops at the cash flows, so here, we add some. With no interest, the money is gone after fifty-two years. At two percent, after sixty-nine. And at just over three percent, it lasts the whole hundred. So for the insurer, a child's policy is also a hundred-year bet on interest rates. |
| 252.8–260.2s | `end` | Children's insurance, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

Child_KR_S is spoken as “child, K R S”, and krlib as “K R lib”. The currency “won” is spoken as “wahn”.

The policy on screen is model point 1 of krlib, as shipped. Its covers, amounts and premium are krlib's composite example, not one insurer's product. Almost all the rates are krlib's stand-ins, because Korean insurers do not publish theirs. The savings follow a table that one insurer published, and krlib runs them off after 60 years.

The model stops at the cash flows. The interest in the scene “Interest makes it last” is added by `data.py`, and krlib does not ship it. The premium that grows at 3% a year is an illustration.

The thousand policies are drawn one by one so that their numbers follow the model's expected counts.

The law in the scene “Savings, not a death benefit” is Article 732 of the Commercial Act, under which a policy on the death of a person under 15 is void. The order of 2016 in the scene “Signed first, born later” comes from the regulator's press release, cited in krlib's `sources.md` for this product as [R2].

Figures: `Child_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
