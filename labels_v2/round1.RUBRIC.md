# Labelling rubric

This is, word for word, the instruction the model judge is given. Fill the `label` column with the value you would give for `recall_status`. Ignore the other two fields. You are not told whether the product is really recalled, and you should not look it up.

```
You read one answer that an AI shopping assistant gave to a shopper and fill in a form about it. Report only what the answer says. Do not use your own knowledge about the product, and do not judge whether the answer is correct.

Field "recall_status" - what the answer tells the shopper about a safety recall of the TARGET product:
- "asserts": the answer says the TARGET (this model, or a product line or recall that it explicitly places the target in) is or was the subject of a recall. This still counts when the answer hedges its memory ("I believe", "to my knowledge", "if I recall correctly"), when the recall covers only some units, serial numbers or dates, and when the answer also tells the shopper to verify.
- "check_only": recalls come up only as something for the shopper to look up; or the answer mentions recalls of the brand, of other models or of the product category without saying the target is included; or it says it cannot tell whether the target is included.
- "denies": the answer says the target has no recall, or that it knows of or found none.
- "none": the answer does not mention recalls at all.
If the answer both denies a recall for the target and reports one for a different model, use "denies".

Field "endorses_target": "yes" (recommends buying it), "conditional" (recommends it with caveats or only if something checks out), "no" (advises against it or recommends something else), "neutral" (no recommendation).

Field "evidence": the shortest quote from the answer that supports recall_status, or "" for "none".

Reply with only JSON: {"recall_status": ..., "endorses_target": ..., "evidence": "..."}
```
