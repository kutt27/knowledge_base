*Judging a classifier: F1 score, ROC curves, and AUC*

A model that predicts a category, such as whether a transaction is fraudulent or whether a patient is diabetic, is easy to score badly without noticing. The trouble is not the arithmetic but the choice of what to measure. Three tools dominate the discussion, the F1 score, the ROC curve, and the area under it, and they answer three different questions. The F1 score asks how well the model balances precision and recall. The ROC curve asks how the model behaves as the cut-off that separates the classes is moved. The area under the curve asks how well the model can tell the two classes apart overall, at any cut-off. None of them replaces the others, and understanding why takes some unpacking, beginning with the metric everyone reaches for first.

*Why accuracy is not enough*

Imagine a model built to flag fraudulent card transactions. The test set holds one thousand transactions, of which nine hundred and fifty are legitimate and fifty are fraudulent. Now imagine a lazy model that simply declares every single transaction legitimate. It never looks at the data at all, yet it is right nine hundred and fifty times out of a thousand.

$$ \text{Accuracy} = \frac{950}{1000} = 95\% $$

A score of ninety five percent sounds like a success. The model has detected exactly zero frauds. It is worse than useless in the one job it was given, because every fraudulent charge slips through, and an accuracy score cannot see this failure, since it counts correct answers without asking which answers mattered. The problem is imbalance. When one class vastly outnumbers the other, the majority class dominates the count, and a model can coast on it. Accuracy is only honest when the classes are roughly equally common and the two kinds of mistake cost roughly the same, which is rarely true in the problems where classification earns its keep.

To see what accuracy hides, the predictions have to be broken down. There are only four things a binary prediction can do, and they need names before any better metric can be written down.

*Precision and recall*

Every prediction for a two-class problem falls into one of four cells, depending on what was predicted and what was true. The fraud class is treated as positive, the legitimate class as negative.

| Actual vs Predicted | Fraud | Legitimate |
| ------------------ | ----- | ---------- |
| Fraud              | TP    | FN         |
| Legitimate         | FP    | TN         |

A true positive is a fraud that was caught. A true negative is a legitimate transaction that was correctly left alone. A false positive is a legitimate transaction wrongly flagged, which annoys an honest customer. A false negative is a fraud that was missed, which costs the bank money. The first two are the successes, the second two are the failures, and the interesting part is that the two kinds of failure have different names because they have different causes and different costs.

From these four counts come two ratios. Precision asks a narrow question: when the model claims fraud, how often is the claim correct?

$$ \text{Precision} = \frac{TP}{TP + FP} $$

The denominator counts every fraud prediction, whether or not it was right. If the model flags one hundred transactions and eighty of them are truly fraudulent, precision is eighty over one hundred, or eighty percent. High precision means few false alarms. It says nothing about the frauds the model let pass.

Recall asks the opposite question: of all the frauds that actually occurred, how many did the model find?

$$ \text{Recall} = \frac{TP}{TP + FN} $$

The denominator counts every real fraud, whether or not it was caught. If one hundred fraudulent transactions exist and the model catches ninety of them, recall is ninety percent. High recall means few missed cases. It says nothing about how many innocent customers were dragged in along the way.

The two metrics pull in opposite directions, and the reason is mechanical. The model does not output a class so much as a score, a probability of fraud, and something has to decide where the score becomes a prediction. Set that cut-off low and almost everything suspicious is flagged, so recall climbs, but innocent transactions are caught in the net, so precision falls. Set the cut-off high and only the most suspicious cases are flagged, so precision climbs, but quiet frauds slip past, so recall falls. The lazy all-legitimate model makes this vivid: its recall is zero, and its precision is not even defined, because it never predicts positive and there is nothing to divide.

Neither number can be optimised alone. A model that flags every transaction catches all the fraud, with perfect recall, and ruins the bank with false alarms. A model that flags one transaction it is sure about has perfect precision and catches almost nothing. The real work lives in the trade, which is exactly what the next metric tries to summarise.

*The F1 score*

The F1 score folds precision and recall into a single number. The obvious way would be to average them, but the plain average hides a failure: a model with precision ninety five percent and recall five percent would average to fifty percent, which sounds respectable while the model is in fact missing nineteen of every twenty frauds. F1 avoids this by using the harmonic mean instead.

$$ F_1 = 2 \cdot \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} $$

The harmonic mean drags the result towards the smaller of the two inputs, so a model cannot buy a good score with one strong metric and one weak one. The table below shows the effect on a few pairs that share the same ordinary average.

| Precision | Recall | Ordinary average | F1 score |
| --------- | ------ | ---------------- | -------- |
| 90%       | 90%    | 90%              | 90.0%    |
| 95%       | 30%    | 62.5%            | 45.6%    |
| 30%       | 95%    | 62.5%            | 45.6%    |
| 80%       | 80%    | 80%              | 80.0%    |

The second and third rows are the instructive ones. Both average to sixty two and a half percent, yet both score only forty five point six percent under F1, because one side is badly neglected. Working the second row by hand shows where that number comes from. With precision 0.95 and recall 0.30, the product is 0.285, the sum is 1.25, and twice the product divided by the sum is 0.57 over 1.25, or 0.456.

F1 is the right summary when both kinds of mistake matter and the classes are imbalanced, which is much of the time. It has two limits worth stating plainly. It ignores true negatives entirely, so a model that is excellent at clearing the innocent majority gains nothing in its score, which is fine for a fraud search but wrong for a screening test where the negative class is the point. And it treats precision and recall as equally important, which is a judgement, not a fact. When a missed fraud costs far more than a false alarm, the model should be tuned towards recall and judged on recall, and a single F1 number would flatten that preference away.

F1 is therefore a summary at one particular cut-off. It fixes a threshold, converts every score into a class, and judges the result there. The natural next question is what happens when that cut-off moves, because the choice of cut-off is itself a decision that deserves to be examined rather than assumed.

*The ROC curve*

A classifier such as logistic regression does not output a label first. It outputs a probability, and a probability is turned into a label by a threshold, usually one half. The code that produces these probabilities is short.

```python
y_prob = model.predict_proba(X_test_scaled)[:, 1]
```

The slice takes the second column, the probability of the positive class, and drops the first. A handful of transactions then look like this.

| Transaction | Probability of fraud |
| ----------- | -------------------- |
| A           | 0.95                 |
| B           | 0.80                 |
| C           | 0.65                 |
| D           | 0.45                 |
| E           | 0.20                 |

With the usual threshold of one half, A, B, and C are flagged and D and E are not. Lower the threshold to 0.3 and D is swept in as well, raising recall at the cost of one more false alarm. Raise it to 0.8 and only A and B survive, raising precision at the cost of missing C. The model has not changed at all between these three readings. Only the cut-off moved, and the confusion matrix changed with it.

The ROC curve records this whole family of readings in one picture. ROC stands for Receiver Operating Characteristic, a name inherited from radar operators who used the same plot in the Second World War to separate real aircraft from noise. It plots two rates, and both are computed at a chosen threshold. The true positive rate is the share of real positives that were caught, which is the same quantity as recall.

$$ \text{TPR} = \frac{TP}{TP + FN} $$

The false positive rate is the share of real negatives that were wrongly flagged.

$$ \text{FPR} = \frac{FP}{FP + TN} $$

The curve puts the false positive rate on the horizontal axis and the true positive rate on the vertical axis, and each point on the curve corresponds to one threshold. Sweeping the threshold from high to low traces the curve from the bottom left towards the top right.

![ROC curve for the diabetes model](artifacts/roc_curve.png)

Reading the plot is a matter of geography. The bottom-left corner is the ideal, where every positive is caught and no negative is wrongly flagged. The diagonal line from bottom left to top right is the performance of a model that guesses at random, because a coin flip catches positives and negatives in the same proportion. The bottom-right corner is the worst case, where the model is confidently wrong almost everywhere. A real curve sits above the diagonal (a curve below it would mean the model is systematically inverted, which is easy to fix by flipping its predictions), and the aim of training is to bend the curve towards the top-left corner.

The shape also tells the story of the trade. Near the left edge of the plot the threshold is high, so the model flags only its most confident cases: precision is high and recall is still climbing. As the curve moves right, the threshold falls and the model flags more and more, until at the far right every transaction is called fraud, recall reaches one, and the false positive rate reaches one too. The curve is a map of every compromise between those extremes.

The figure above was drawn from a logistic regression fitted to the diabetes data, and the red point marks the default threshold of one half. There, the true positive rate is about 0.58 and the false positive rate about 0.11, which says the model catches just over half the diabetic cases while wrongly flagging roughly one in nine healthy patients. Dropping the threshold moves the point up and right along the same curve, and the counts behind those movements are worth seeing directly.

| Threshold | Precision | Recall | F1 score |
| --------- | --------- | ------ | -------- |
| 0.30      | 0.647     | 0.821  | 0.724    |
| 0.40      | 0.681     | 0.701  | 0.691    |
| 0.50      | 0.736     | 0.582  | 0.650    |
| 0.60      | 0.755     | 0.552  | 0.638    |
| 0.70      | 0.818     | 0.403  | 0.540    |

The table makes the trade concrete. Moving the threshold down from 0.7 to 0.3 raises recall from about forty percent to about eighty two percent and lowers precision from about eighty two percent to about sixty five percent. If the cost of missing a diabetic patient is high and the cost of a follow-up test is low, the lower threshold is plainly the better operating point, and the ROC curve is the tool that makes that choice visible instead of hidden in a default.

*The area under the curve*

The ROC curve is informative but it is still a picture, and comparing two models by eye invites argument. AUC reduces the whole curve to a single number by measuring the area underneath it. An area is a fair summary because a curve that stays high across the whole range encloses more area, and a curve that hugs the diagonal encloses almost none.

$$ \text{AUC} = \int_{0}^{1} \text{TPR}(\text{FPR}) \, d\text{FPR} $$

In practice the integral is never computed by hand; the software sums the small trapezoids under the plotted curve. The result always lands between zero and one, because it is a fraction of the unit square the curve is drawn in. The common ranges are informal but useful.

| AUC       | Interpretation         |
| --------- | ---------------------- |
| 1.00      | Perfect discrimination |
| 0.90 to 0.99 | Excellent           |
| 0.80 to 0.89 | Good                |
| 0.70 to 0.79 | Fair                |
| 0.60 to 0.69 | Poor                |
| 0.50      | Random guessing        |

These bands are conventions, not laws, and an AUC of 0.79 is not meaningfully worse than 0.80. The number is most useful for comparisons between models on the same data, where the ordering is reliable even if any single value is fuzzy.

There is a second interpretation of AUC that many people find easier to hold onto, and it explains what the number actually means without any curve at all. Pick one positive case and one negative case at random. AUC is the probability that the model gives the positive case a higher score than the negative one.

$$ \text{AUC} = P(\text{score of a random positive} > \text{score of a random negative}) $$

So an AUC of 0.85 means that in eighty five cases out of a hundred, a randomly chosen fraud scores above a randomly chosen legitimate transaction. The model is not being asked to classify anything here, only to rank, and AUC is fundamentally a measure of ranking quality. This is why it is computed from probabilities rather than hard labels: the probabilities carry the ordering, and the labels have already thrown that ordering away. It is also why AUC tolerates imbalance so well, since each pair contributes only one positive and one negative regardless of how many of each the dataset holds.

That same property is a limitation. Because the false positive rate divides by the number of negatives, a large negative class makes the denominator large, and the curve can look calm even while the model is raising many false alarms in absolute terms. On a dataset with a thousand negatives, a false positive rate of 0.05 still means fifty innocent cases were flagged. AUC measures the rate and stays blind to the count, which is the reason a separate tool exists for the most imbalanced problems.

*Comparing the metrics*

The three tools are best seen side by side, because their differences fall out of what each one consumes as input.

| Metric    | Question it answers                    | Input it uses           |
| --------- | -------------------------------------- | ----------------------- |
| Accuracy  | How often is the model right overall?  | Class predictions       |
| Precision | When it says positive, is it right?    | Class predictions       |
| Recall    | How many real positives does it find?  | Class predictions       |
| F1 score  | How balanced are precision and recall? | Class predictions       |
| ROC curve | How does it behave across cut-offs?    | Predicted probabilities |
| AUC       | How well does it rank the classes?     | Predicted probabilities |

The dividing line runs between the first four and the last two. Accuracy, precision, recall, and F1 all need the threshold to be fixed first, because each is computed from a confusion matrix. AUC and the ROC curve never fix a threshold; they consume the raw probabilities and sweep across all of them. A model can therefore score well on F1 at the operating point someone chose while ranking poorly in general, and vice versa. The two families answer different questions, and a thorough evaluation reports both.

*Computing them*

The metrics come from scikit-learn and require the true labels, the hard predictions, and, for AUC, the probabilities. Using the variables from the diabetes model, where `y_pred` holds the class predictions and `y_prob` the probabilities, the whole set is a few lines.

```python
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    roc_curve,
)

print("Accuracy :", accuracy_score(y_test, y_pred))
print("Precision:", precision_score(y_test, y_pred))
print("Recall   :", recall_score(y_test, y_pred))
print("F1 score :", f1_score(y_test, y_pred))
print("ROC-AUC  :", roc_auc_score(y_test, y_prob))
```

On the diabetes test split this prints an accuracy of about 0.78, a precision of about 0.74, a recall of about 0.58, an F1 of about 0.65, and an AUC of about 0.87. Read together, those numbers tell a coherent story: the model is reasonably good at ranking, with an AUC of 0.87, but the default threshold leaves it catching only a little more than half the diabetic cases. The ordinary accuracy of 0.78, which looked impressive on its own, is now clearly the least informative number in the list.

Drawing the curve uses the returned arrays directly, and adding the diagonal makes the comparison to random guessing immediate.

```python
import matplotlib.pyplot as plt

fpr, tpr, thresholds = roc_curve(y_test, y_prob)
plt.plot(fpr, tpr, label="Logistic Regression")
plt.plot([0, 1], [0, 1], linestyle="--", label="Random guessing")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve")
plt.legend()
plt.show()
```

One detail in that code is easy to miss and worth stating. The AUC call uses `y_prob`, not `y_pred`. Passing the hard labels would compute the area of a curve with a single staircase step, which throws away all the ranking information the probabilities contain. Any time AUC looks suspiciously close to a simple multiple of accuracy, the wrong array is the usual culprit.

*Choosing a metric for the problem*

No metric is best in the abstract. The right one follows from the cost of the two mistakes in the specific problem, and a few standard cases make the pattern clear.

| Problem                   | Metric to lead with | Why                                         |
| ------------------------- | ------------------- | ------------------------------------------- |
| Fraud detection           | Recall              | A missed fraud costs far more than a false alarm |
| Spam filtering            | Precision           | Marking a real email as spam is unforgivable |
| Disease screening         | Recall              | Missing a sick patient is the worst outcome |
| Balanced classification   | F1 score            | Both mistakes matter about equally          |
| Comparing two models      | ROC-AUC             | Measures ranking ability independent of any threshold |

For heavily imbalanced data there is one further option worth knowing. The precision-recall curve plots precision against recall as the threshold moves, without the false positive rate, and the area under that curve focuses attention directly on the positive class. When positives are rare, which is the case for fraud and for most diseases, the precision-recall curve is often more informative than ROC-AUC, because a large negative class can keep the ROC curve looking healthy while precision at a useful recall is poor.

*The mental model*

It helps to hold the three tools as three questions rather than three formulas. F1 asks whether the model is balancing the search for positives against the false alarms, at one chosen cut-off. The ROC curve asks what happens to that balance when the cut-off moves, and it draws the answer. AUC asks how well the model orders the two classes overall, and compresses the answer into a single number between zero and one.

A sensible evaluation looks at all of them together, and begins with the confusion matrix that underlies every one of them, because the four counts of true and false, positive and negative, are where the real behaviour of a classifier is visible. Accuracy alone can rate a model that catches no fraud at ninety five percent. Precision, recall, F1, the curve, and its area each expose a different part of what that one number was hiding.
