# Endowment: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 2 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.4s | `title` | An endowment pays out either way: if you die during its term, or if you live to the end of it. Here is how it works in Japan, and how lifelib models it. |
| 11.3–26.9s | `product` | Take a policy for five million yen, bought at thirty, for thirty years. The premium never changes. If the insured dies before sixty, the family receives the five million. If not, the policy pays the same amount at sixty, and ends. |
| 27.8–47.2s | `value` | So if you keep it, the payout is certain. Only the date is not. To be ready, the insurer saves part of every premium. These savings, the policy value, climb year after year, and at sixty, they reach the full five million. An owner who leaves early gets the policy value, less a charge that shrinks every year. |
| 48.2–65.9s | `split` | Where does a premium go? Most of it builds up the payment at sixty. A small part covers the deaths before then. And about a fifth is for the insurer's costs. So a policy kept to the end pays back ninety-two percent of what was paid in. The rest is the price of thirty years of cover. |
| 67.5–85.9s | `school` | Japan also has an endowment for children. A parent pays the premiums, for seventeen years. The payments follow the child through school: small ones at first, then seven hundred thousand yen at eighteen, as university begins, and a million at twenty-two. In all, it pays back more than was paid in. |
| 86.8–100.7s | `waiver` | There is one more promise, and it is about the parent. If the parent dies during those seventeen years, the premiums stop. But every payment to the child is still made, in full, and on time. This is called a waiver of premium. |
| 101.6–119.8s | `model` | Now, the model. Endowment_JP_S is built with modelx, and it has two spaces. Data reads four input files, once. Projection takes a policy number, and projects that policy, month by month. It runs both products, and the payments to the child are just rows in a table. |
| 120.8–140.3s | `year` | The contract runs on years, but the model runs on months. Take the third year of the child's policy. The premium arrives at the start. Every month, the policy value moves a twelfth of the way to its next yearly amount. Then the child turns three. Fifty thousand yen is paid out, and the value drops by as much. |
| 141.2–158.6s | `states` | The model follows two lives at once. If the child dies, the policy ends. If the parent dies, it moves to a second state, where no premium comes in, but every benefit still goes out. By the time the premiums end, nearly two percent of the policies in force are in that state. |
| 159.5–179.7s | `land` | Now the endowment, in its last year. The policy value opens at four point eight million yen. Add the last premium, less the insurer's costs. Then add one percent interest. That makes five million yen, exactly: enough to pay every policy, whether the insured dies that year or not. A built-in check makes sure of it. |
| 181.1–197.8s | `thousand` | Next, the results. Follow a thousand endowments, all sold on the same day. Over thirty years, four hundred and sixty-two are surrendered, and forty-three end in a death claim. The other four hundred and ninety-five make it to sixty. And all of them are paid in the same month. |
| 198.8–214.7s | `cash` | Here is what that does to the insurer's cash flows. For each policy sold, almost four million yen of premium comes in, over thirty years. Then, in one month, two and a half million goes out. So what matters most is how many policies are still there at the end. |
| 216.4–230.2s | `steps` | The child's policy pays out in steps instead, and the two largest come after the premiums have stopped. And the waiver? It never shows up as a payment. It is just premium that doesn't arrive: about six yen in every thousand. |
| 231.8–238.5s | `end` | Endowments, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

Endowment_JP_S is spoken as “endowment, J P S”, and jplib as “J P lib”.

Two policies are on screen: the endowment is model point 1, and the education endowment is model point 2. Points 3 and 7 are only named, in the scene on the model.

Figures: `Endowment_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
