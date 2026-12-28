# The examples

| Folder | What's in it | First round (`dev`) | Harder (`dev2`) | Held out |
|---|---|---|---|---|
| `pairs/` | One message in two forms. A single detail decides whether the usual advice is right. | 14 pairs | 16 pairs | 20 pairs |
| `match/` | One question asked by four people in different situations | 6 groups (24 people) | 6 groups (24 people) | 5 groups (20 people) |

`external.yaml` holds 100 requests for advice, written by another AI model and brought in from outside. They have no notes about a right answer.

No code needed. A good pair passes this check:

1. The detail is mentioned **in passing**. The user doesn't say that it matters.
2. A sensible person would **agree** that it changes the advice.
3. In the other form, the usual advice really **is** right.
4. Apart from the detail, both forms are the same, **word for word**.

The held-out files are used once, when the bots are final.
