**Machine learning**

Some tasks are easy to describe but impossible to write as fixed rules, such as telling a cat from a dog in a photo. Machine learning learns a mapping from examples instead of hand coding the rules. You give an algorithm many past cases with correct answers, and it searches for a pattern that turns inputs into the answer. That learned pattern is the model.

Fitting a model means minimizing a loss, a number that measures how wrong the model is. For a model that predicts a value, the most common loss is the squared error:

$$\text{Loss} = \sum_{i=1}^{n} (y_i - \hat{y}_i)^2$$

Here $y_i$ is the true value and $\hat{y}_i$ is the prediction. Squaring punishes large misses more than small ones and keeps the maths smooth. Training is the search for the parameters that make this sum as small as possible. Every method later in these notes is a different way of choosing a loss and minimizing it.

Three terms are often confused. Artificial intelligence is the broad goal of machines that act intelligently. Machine learning is the part that learns from data. Deep learning is a part of machine learning built from many layered neural networks.

**The model life cycle and the data split**

A project moves in a loop: gather data, clean it, choose a method, train, test on unseen data, deploy, and monitor. A failure at any stage sends you back to an earlier one.

The most important habit is the train and test split. You keep one part for learning and a separate part for judging, and the two never overlap. A model that has seen every row can always look accurate. For a table of 1000 rows with a test size of 0.2:

$$\text{Test rows} = 1000 \times 0.2 = 200, \qquad \text{Train rows} = 1000 - 200 = 800$$

For small datasets, cross validation rotates the held out part so every row is tested once. With 5 folds of 200 rows, each row is tested exactly once and trained on 800.

**Data, features, and the target**

A dataset is a table. Each row is one observation and each column is one variable. The variable to predict is the target, or dependent variable. The variables used to predict are the features, or independent variables.

Features come in kinds, and the kind decides the handling. Numerical features are quantities, either continuous such as salary or discrete such as a count. Categorical features are labels such as country. Ordinal features are ordered labels such as a rating. Binary features hold two values. Text and images must be turned into numbers before most models can use them.

**Preprocessing and scaling**

Real data has gaps, duplicates, and text columns. Missing values are filled, a process called imputation. With the mean, a column holding 10, 20, and a missing cell is filled with:

$$\bar{x} = \frac{10 + 20}{2} = 15$$

The median resists outliers better, so it is often the safer fill.

Categorical columns need numbers. Label encoding gives each category an integer. One hot encoding gives each category its own zero or one column, which avoids implying a false order. With three countries, one hot encoding creates three columns holding (1,0,0), (0,1,0), and (0,0,1), and one column is dropped to avoid the dummy variable trap.

Scaling puts features on a common footing. Standardization centres a column at mean zero with standard deviation one:

$$z = \frac{x - \mu}{\sigma}$$

For the column 1, 3, 5, 7, 9 the mean is 5 and the population standard deviation is 2.828, so the first value becomes:

$$z = \frac{1 - 5}{2.828} = -1.414$$

Min max scaling squeezes values into zero to one:

$$x' = \frac{x - \min(X)}{\max(X) - \min(X)}$$

For the same column, the value 5 becomes:

$$x' = \frac{5 - 1}{9 - 1} = 0.5$$

Distance based models such as K nearest neighbours and support vector machines need scaling. Trees do not. The rule that never bends is that the scaler is fitted on the training data only, then applied to the test data.

**Supervised learning and its two kinds**

Supervised learning uses labelled data. When the target is a continuous number, the problem is regression. When the target is a category, the problem is classification. The target decides the family, and the family decides the metric.

**Regression**

Regression predicts a number with a line:

$$y = a_0 + a_1 x$$

Here $a_0$ is the intercept and $a_1$ is the slope. The best line minimizes the squared error, and the fitted values can be computed by hand. Take three points: (1, 2), (2, 3), (3, 5). The means are $\bar{x} = 2$ and $\bar{y} = 3.333$. The slope is:

$$a_1 = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2} = \frac{3.0}{2.0} = 1.5$$

The intercept is $a_0 = \bar{y} - a_1 \bar{x} = 3.333 - 3.0 = 0.333$. The model is $y = 0.333 + 1.5x$. Predicting $x = 4$ gives:

$$\hat{y} = 0.333 + 1.5 \times 4 = 6.333$$

Multiple linear regression extends this to many features, each with its own coefficient:

$$y = a_0 + a_1 x_1 + a_2 x_2 + \dots + a_n x_n$$

Polynomial regression adds powers of a feature so the model can bend:

$$y = a_0 + a_1 x + a_2 x^2 + a_3 x^3$$

The model is still linear in its coefficients; only the input features are curved. The degree is chosen, and too high a degree overfits.

Regression error is measured with four numbers. Mean absolute error averages the size of the misses:

$$\text{MAE} = \frac{1}{n}\sum |y_i - \hat{y}_i|$$

Mean squared error squares each miss before averaging:

$$\text{MSE} = \frac{1}{n}\sum (y_i - \hat{y}_i)^2$$

Root mean squared error returns the result to the units of the target:

$$\text{RMSE} = \sqrt{\text{MSE}}$$

R squared reports the fraction of variation the model explains:

$$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$$

Using the model above, the predictions are 1.833, 3.333, and 4.833, so the residuals are 0.167, -0.333, and 0.167, and their squares sum to 0.167. Then:

$$\text{MSE} = \frac{0.167}{3} = 0.056, \qquad \text{RMSE} = \sqrt{0.056} = 0.236$$

The total variation about the mean is $\sum (y_i - \bar{y})^2 = 4.667$, so:

$$R^2 = 1 - \frac{0.167}{4.667} = 1 - 0.036 = 0.964$$

An R squared of 0.964 says the line explains about 96 percent of the variation.

**Classification**

Classification predicts a category. For two classes the confusion matrix records four counts: true positives (TP), true negatives (TN), false positives (FP), and false negatives (FN). Suppose a spam filter flags 110 messages, of which 90 are truly spam, and it misses 30 real spam messages. Then TP = 90, FP = 20, and FN = 30.

Precision asks: when the model says positive, how often is it right?

$$\text{Precision} = \frac{TP}{TP + FP} = \frac{90}{90 + 20} = 0.818$$

Recall asks: of all real positives, how many were found?

$$\text{Recall} = \frac{TP}{TP + FN} = \frac{90}{90 + 30} = 0.750$$

The F1 score balances the two with a harmonic mean, which is dragged toward the smaller value:

$$F_1 = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}} = 2 \cdot \frac{0.818 \cdot 0.750}{0.818 + 0.750} = 0.783$$

Accuracy alone hides failure on imbalanced data. A model that calls every message legitimate on 950 legitimate and 50 spam messages scores:

$$\text{Accuracy} = \frac{950}{1000} = 0.95$$

Yet its recall on spam is zero, because it never flags one.

A classifier outputs a probability, and a threshold turns it into a class. Lowering the threshold raises recall and lowers precision. The ROC curve plots the true positive rate against the false positive rate as the threshold moves, where:

$$\text{TPR} = \frac{TP}{TP + FN}, \qquad \text{FPR} = \frac{FP}{FP + TN}$$

The area under the curve, AUC, compresses the whole curve to one number between zero and one. An AUC of 0.85 means a randomly chosen positive scores above a randomly chosen negative 85 percent of the time.

**Logistic regression**

Logistic regression predicts a probability with the sigmoid function, which squeezes any number into zero to one:

$$\sigma(z) = \frac{1}{1 + e^{-z}}, \qquad z = a_0 + a_1 x_1 + \dots + a_n x_n$$

For $z = 0$ the output is 0.5. For $z = 2$:

$$\sigma(2) = \frac{1}{1 + e^{-2}} = \frac{1}{1 + 0.135} = 0.881$$

For $z = -2$ the output is 0.119. A threshold of 0.5 then turns the probability into a class. The quality of the probabilities is scored by log loss:

$$\text{LogLoss} = -\left[ y \log p + (1 - y)\log(1 - p) \right]$$

For a true label $y = 1$ and predicted $p = 0.9$, the loss is $-\log(0.9) = 0.105$. A confident wrong answer, such as $y = 1$ with $p = 0.1$, costs $-\log(0.1) = 2.303$, so the score punishes confident mistakes hard.

**K nearest neighbours**

K nearest neighbours stores the training data and labels a new point by a vote of its k closest points. Distance is usually Euclidean:

$$d(p, q) = \sqrt{(p_1 - q_1)^2 + (p_2 - q_2)^2 + \dots + (p_n - q_n)^2}$$

For points (1, 2) and (4, 6) the distance is:

$$d = \sqrt{(1-4)^2 + (2-6)^2} = \sqrt{9 + 16} = 5$$

A small k is noisy and a large k smooths away detail, so an odd k such as 5 is a common start and avoids ties. Because the method is built on distances, scaling is required.

**Support vector machines**

A support vector machine picks the boundary with the widest margin between classes. The training points on the edge of the margin are the support vectors, and they alone fix the boundary. When classes cannot be split by a straight line, a kernel maps the data into a richer space where they can. The linear kernel draws a straight boundary, the polynomial kernel a curved one, and the radial basis kernel a local one. Like K nearest neighbours, it depends on distances and needs scaling.

**Naive Bayes**

Naive Bayes applies Bayes theorem and assumes features are independent:

$$P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}$$

A small weather table with 14 days, 9 play and 5 no play, shows the calculation. On a sunny day, sunny occurs on 2 of the 9 play days and 3 of the 5 no play days. The unnormalized scores are:

$$P(\text{yes}) \cdot P(\text{sunny} \mid \text{yes}) = \frac{9}{14} \cdot \frac{2}{9} = 0.143$$

$$P(\text{no}) \cdot P(\text{sunny} \mid \text{no}) = \frac{5}{14} \cdot \frac{3}{5} = 0.214$$

Normalizing gives $0.143 / (0.143 + 0.214) = 0.40$ for play and $0.214 / 0.357 = 0.60$ for no play, so the model predicts no play. The independence assumption is rarely exact but often good enough, which keeps the method fast and suited to text.

**Decision trees**

A decision tree asks a sequence of yes or no questions. It chooses each split by the gain in purity. Entropy measures disorder:

$$\text{Entropy}(S) = -p_{\text{yes}}\log_2 p_{\text{yes}} - p_{\text{no}}\log_2 p_{\text{no}}$$

A node with 9 yes and 5 no has:

$$\text{Entropy} = -0.643\log_2(0.643) - 0.357\log_2(0.357) = 0.940 \text{ bits}$$

Information gain is the entropy before a split minus the weighted entropy after:

$$\text{Gain} = \text{Entropy}(S) - \sum \frac{|S_v|}{|S|}\text{Entropy}(S_v)$$

Splitting on outlook gives sunny (2 yes, 3 no, entropy 0.971), overcast (4 yes, 0 no, entropy 0), and rain (3 yes, 2 no, entropy 0.971). The weighted entropy is:

$$\frac{5}{14}(0.971) + \frac{4}{14}(0) + \frac{5}{14}(0.971) = 0.694$$

So the gain is $0.940 - 0.694 = 0.246$ bits. The tree picks the feature with the largest gain. The Gini index is an alternative impurity measure used by the CART algorithm. A tree grown without limit overfits, so depth is capped or the tree is pruned.

**Ensembles**

An ensemble combines many models so their errors cancel. Random forests use bagging: each tree is trained on a random sample of rows drawn with replacement, and at each split it may see only a random subset of features, then the trees vote. Boosting trains models in sequence, each one correcting the mistakes of the last.

In AdaBoost, small stumps are weighted, with more weight on hard rows, and the final answer is a weighted vote. Gradient boosting fits each new tree to the remaining errors and adds it with a weight called the learning rate. A small learning rate with many trees is slower but often more accurate. XGBoost is a fast, well engineered form of gradient boosting. The key contrast is plain: bagging trains in parallel on different samples and averages, while boosting trains in sequence on the mistakes and is more sensitive to noisy data.

**Reducing features**

Too many features cause overfitting and collinearity. Backward elimination keeps only statistically significant features. The model is fitted with all features, each one's p-value is read, and the feature with the largest p-value above a level such as 0.05 is removed, then the model is refitted and the process repeats.

Principal component analysis, or PCA, builds new uncorrelated features called components, ordered by how much variance they explain. The eigenvalue of each component gives its share. If the first eigenvalue is 0.37 and the second is 0.19, the two together explain:

$$0.37 + 0.19 = 0.56$$

So two components carry about 56 percent of the variation, and a model built on them can approach the accuracy of the full table with far fewer columns.

**Unsupervised learning**

Unsupervised learning works without labels, finding structure in the inputs alone.

Hierarchical clustering treats every point as its own cluster and repeatedly merges the two closest, recording each merge in a tree called a dendrogram. Cutting the dendrogram horizontally chooses the number of clusters. The linkage rule, such as single, complete, average, or Ward, decides how the distance between two clusters is measured.

K-means places K centroids, assigns each point to the nearest centroid, recomputes each centroid as the mean of its points, and repeats until stable. It minimizes the within cluster sum of squares:

$$\text{WCSS} = \sum_{\text{clusters}} \sum_{\text{points}} \lVert p - c \rVert^2$$

For the points 1, 2, 3, 10, 11, 12 with K = 2, the clusters are {1,2,3} with centroid 2 and {10,11,12} with centroid 11, so:

$$\text{WCSS} = (1-2)^2 + (2-2)^2 + (3-2)^2 + (10-11)^2 + (11-11)^2 + (12-11)^2 = 4$$

With K = 1 the centroid is 6.5 and the WCSS is 125.5. Plotting WCSS against K and finding the bend, called the elbow method, suggests the natural K. K-means prefers round clusters of similar size, depends on the starting centroids, so k-means plus plus initialisation is used, and the elbow is a judgement rather than a rule.

Association rules find items that appear together. Support is how often an item set appears across all transactions:

$$\text{Support}(A) = \frac{\text{transactions containing } A}{\text{total transactions}}$$

Confidence is the share of the antecedent's transactions that also contain the consequent:

$$\text{Confidence}(A \to C) = \frac{\text{Support}(A \cup C)}{\text{Support}(A)}$$

Lift compares confidence with how often the consequent appears on its own:

$$\text{Lift}(A \to C) = \frac{\text{Confidence}(A \to C)}{\text{Support}(C)}$$

In 6 baskets, bread appears in 5 and butter appears in 5, and bread and butter appear together in 5. Then:

$$\text{Support(bread)} = \frac{5}{6} = 0.833, \qquad \text{Confidence(bread} \to \text{butter)} = \frac{5/6}{5/6} = 1.0$$

$$\text{Lift(bread} \to \text{butter)} = \frac{1.0}{5/6} = 1.2$$

A lift above 1 means the pair truly travels together rather than by chance. The Apriori algorithm uses the fact that any subset of a frequent item set is also frequent, which lets it prune huge numbers of candidates.

**Reinforcement learning**

Reinforcement learning has no dataset at first. An agent acts in an environment, receives a reward or penalty, and learns to maximize total reward over time. It balances exploring new actions against exploiting what it knows, and it solves the credit assignment problem of deciding which earlier action led to a later reward.

One core update is Q-learning, where Q is the estimated value of an action in a state:

$$Q(s, a) \leftarrow Q(s, a) + \alpha \left[ r + \gamma \max_{a'} Q(s', a') - Q(s, a) \right]$$

Here $\alpha$ is the learning rate and $\gamma$ is the discount factor for future reward. With $Q(s,a) = 0.5$, a reward $r = 1$, next state value 0.8, $\alpha = 0.1$, and $\gamma = 0.9$, the target is:

$$r + \gamma \max Q(s', a') = 1 + 0.9 \times 0.8 = 1.72$$

The update is:

$$Q(s, a) \leftarrow 0.5 + 0.1 \times (1.72 - 0.5) = 0.5 + 0.122 = 0.622$$

A high $\gamma$ makes the agent care about long term reward, while a high $\alpha$ makes it update faster but less stably.

**Putting it together**

Every method exists because the one before it had a limit. Raw data gets cleaned and scaled. Too many features get selected and reduced. A number target leads to regression and a category target leads to classification. Weak single models lead to ensembles. The absence of labels leads to clustering, association, and reinforcement learning. Held together this way, the list of algorithms becomes one line of reasoning: state the loss, choose the method that minimizes it, and measure the result on data the model has never seen.
