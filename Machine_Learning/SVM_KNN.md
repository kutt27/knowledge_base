# Supervised Learning: K-Nearest Neighbors, Naive Bayes, Decision Trees, and Support Vector Machines

These notes develop four supervised-learning algorithms from their underlying assumptions. K nearest neighbours uses geometric proximity, Naive Bayes uses probabilistic inference, decision trees use recursive partitioning, and support vector machines use a maximum-margin boundary that can be pushed into richer feature spaces through kernels. Each is a different way of extracting predictive structure from data, and each makes a different bargain about what kind of structure is worth assuming.

*K nearest neighbours*

Suppose a dataset contains observations whose classes are known, and a new observation arrives for which we need a prediction. K nearest neighbours begins with a local-similarity hypothesis: observations that are close in feature space are likely to have similar targets. Rather than learning a global equation during training, it simply retains the training observations and, at prediction time, finds the training examples closest to the new observation and aggregates their labels. This is why it is called a lazy or instance-based learner. Almost all of the work happens during prediction, not during fitting.

An observation with $d$ features is represented as a vector,

$$
x=(x_1,x_2,\ldots,x_d)\in\mathbb{R}^d,
$$

and a distance function decides what "similar" means. The most familiar choice is Euclidean distance,

$$
d(x,z)=\sqrt{\sum_{j=1}^{d}(x_j-z_j)^2},
$$

which is straight-line distance in two dimensions and the same geometry generalized to higher dimensions. Other measures can be more appropriate for particular data. Manhattan distance sums the absolute differences along each coordinate axis, Minkowski distance is a family that includes both the Euclidean and Manhattan cases, Hamming distance counts the differing positions in categorical or binary representations, and cosine distance compares the orientation of two vectors and is often useful for text. The choice of distance is part of the model's assumptions, not merely an implementation detail, because it defines which observations count as neighbours in the first place.

*How a prediction is made*

Let the training set be

$$
D=\{(x_1,y_1),\ldots,(x_n,y_n)\}.
$$

For a query point $x_q$, K nearest neighbours computes the distance from $x_q$ to every training observation, selects the $k$ smallest distances, and aggregates the labels of those neighbours. For classification the majority-vote rule is

$$
\hat y(x_q)=\operatorname{mode}\{y_i:x_i\in N_k(x_q)\},
$$

where $N_k(x_q)$ is the set of the $k$ nearest observations. For regression the usual prediction is the mean target value among the neighbours,

$$
\hat y(x_q)=\frac{1}{k}\sum_{x_i\in N_k(x_q)}y_i.
$$

![KNN neighborhood around a query point](images/knn_neighborhood.png)

*The query point is classified using the labels of its nearest training observations.*

*Choosing the number of neighbours*

The value of $k$ controls how local the prediction is. When $k=1$, a single observation determines the prediction, which makes the model sensitive to noise, outliers, and mislabeled examples. As $k$ increases the prediction incorporates a larger region and becomes less sensitive to individual points, but local structure may be blurred. This is a bias-variance trade-off: a small $k$ gives low bias and high variance, while a large $k$ gives higher bias and lower variance. The value should be selected using validation or cross-validation. An odd value can reduce tied votes in binary classification, though it does not eliminate ties in the multiclass setting.

Ordinary voting gives every selected neighbour equal influence, but a weighted version gives closer observations more influence. A simple weight is

$$
w_i=\frac{1}{d(x_q,x_i)+\epsilon},
$$

and the score for a class $c$ is

$$
S_c(x_q)=\sum_{x_i\in N_k(x_q)}w_i\,\mathbf{1}(y_i=c).
$$

The predicted class is the one with the largest score, and the small $\epsilon$ prevents division by zero when a training point exactly matches the query.

*Scaling and cost*

Feature scaling matters a great deal for K nearest neighbours. Suppose one feature is age, ranging from 18 to 70, and another is annual income, ranging from ten thousand to two hundred thousand. Under raw Euclidean distance the income differences dominate simply because of their numerical scale, and the resulting geometry reflects units rather than meaningful similarity. A common remedy is standardization,

$$
z_j=\frac{x_j-\mu_j}{\sigma_j},
$$

where $\mu_j$ and $\sigma_j$ are computed from the training data only. Fitting the scaler on the test set leaks information. Scaling is not automatically the right treatment for every feature type, though; binary, ordinal, categorical, and sparse features may need different preprocessing or a distance designed for them.

The computational profile follows directly from the design. With $n$ training observations and $d$ features, brute-force K nearest neighbours stores roughly $O(nd)$ values and computes roughly $O(nd)$ distances per query, and fully sorting those distances costs $O(n\log n)$, although selection methods can avoid a complete sort. KD trees and ball trees accelerate retrieval in some low- or moderate-dimensional settings, but their advantage often diminishes in high dimensions. This connects to the curse of dimensionality: as dimensionality grows, the volume of feature space expands rapidly, and with a fixed number of observations the data become sparse. The nearest point may no longer be meaningfully close, and relative distances become less discriminative. K nearest neighbours can therefore struggle with high-dimensional raw data unless feature selection, dimensionality reduction, or a suitable learned representation makes the neighbourhoods informative.

Its strengths and limitations come from the same design. It is simple, can model nonlinear boundaries, and makes few assumptions about a global functional form, so it can work well when the dataset is moderate in size and local neighbourhoods are meaningful. Equally, prediction can be expensive, memory grows with the training set, scaling and the distance choice matter, irrelevant features can distort neighbourhoods, and high-dimensional spaces undermine the very notion of proximity.

*Naive Bayes*

Naive Bayes asks a direct probabilistic question: given the observed features, which class has the highest posterior probability? Let $C$ be a class and $X$ the observed evidence. Bayes' theorem relates the probability of a class after observing evidence to the prior probability of the class and the likelihood of the evidence under that class,

$$
P(C\mid X)=\frac{P(X\mid C)P(C)}{P(X)}.
$$

Here $P(C)$ is the prior, the class probability before observing the current features. $P(X\mid C)$ is the likelihood, which measures how probable the evidence is under the class. $P(X)$ is the evidence, the overall probability of observing those features, and $P(C\mid X)$ is the posterior, the updated class probability after the evidence is taken into account.

![Bayesian updating example](images/naive_bayes_update.png)

A small example makes the update concrete. Suppose the prior probability of spam is thirty percent and of a legitimate message is seventy percent,

$$
P(\mathrm{Spam})=0.30,\qquad P(\mathrm{Legitimate})=0.70,
$$

and suppose the word "winner" appears with the following probabilities,

$$
P(\mathrm{Winner}\mid\mathrm{Spam})=0.60,\qquad P(\mathrm{Winner}\mid\mathrm{Legitimate})=0.05.
$$

The total probability of observing the word is then

$$
P(\mathrm{Winner})=0.60(0.30)+0.05(0.70)=0.215,
$$

so the posterior probability of spam given the word is

$$
P(\mathrm{Spam}\mid\mathrm{Winner})=\frac{0.60(0.30)}{0.215}\approx0.8372.
$$

The prior probability of spam was thirty percent, but observing "winner" raises the posterior to roughly eighty-three percent. The evidence is influential because the word is much more likely in spam than in legitimate messages.

*The independence assumption*

For $d$ features the evidence is a vector,

$$
X=(x_1,x_2,\ldots,x_d),
$$

and a full likelihood would require estimating the joint probability

$$
P(x_1,x_2,\ldots,x_d\mid C),
$$

which is difficult when many feature combinations are possible. Naive Bayes makes the simplifying assumption that the features are conditionally independent given the class,

$$
P(x_1,\ldots,x_d\mid C)=\prod_{j=1}^{d}P(x_j\mid C),
$$

so the classification rule becomes

$$
P(C\mid X)\propto P(C)\prod_{j=1}^{d}P(x_j\mid C),
$$

and the predicted class is

$$
\hat C=\arg\max_C P(C)\prod_{j=1}^{d}P(x_j\mid C).
$$

The denominator $P(X)$ is omitted because it is identical for every candidate class, so it cannot change which class wins. The assumption is called naive because real features are often correlated. Words such as "cheap" and "discount" may co-occur, yet Naive Bayes treats them as independent once the class is known. Despite this simplification, the method can work well when class information is spread across many features.

*A worked example with smoothing*

Consider fourteen observations, nine in class Yes and five in class No, in which a value Sunny occurs twice among the Yes observations and three times among the No observations. The priors are

$$
P(Yes)=\frac{9}{14},\qquad P(No)=\frac{5}{14},
$$

and the likelihoods are

$$
P(\mathrm{Sunny}\mid Yes)=\frac{2}{9},\qquad P(\mathrm{Sunny}\mid No)=\frac{3}{5}.
$$

The unnormalized scores are therefore

$$
\mathrm{Score}(Yes)=\frac{9}{14}\cdot\frac{2}{9}=\frac{2}{14},\qquad
\mathrm{Score}(No)=\frac{5}{14}\cdot\frac{3}{5}=\frac{3}{14},
$$

and normalizing them gives

$$
P(Yes\mid\mathrm{Sunny})=\frac{2}{2+3}=0.40,\qquad
P(No\mid\mathrm{Sunny})=\frac{3}{2+3}=0.60.
$$

The prediction is No. With multiple features, Naive Bayes multiplies the class-conditional likelihoods under its independence assumption.

For a categorical feature the probability is estimated as

$$
P(x_j=v\mid C)=\frac{\operatorname{count}(x_j=v,C)}{\operatorname{count}(C)},
$$

but a value never observed within a class receives probability zero, and because the method multiplies likelihoods, a single zero forces the entire class score to zero. Additive smoothing avoids this. With smoothing parameter $\alpha$,

$$
P(x_j=v\mid C)=\frac{\operatorname{count}(x_j=v,C)+\alpha}{\operatorname{count}(C)+\alpha K},
$$

where $K$ is the number of possible values of the feature. The case $\alpha=1$ is Laplace smoothing. This denominator is appropriate for a categorical feature with $K$ possible values, and it is not a universal formula for every Naive Bayes variant.

*Working with logarithms*

Multiplying many small probabilities can cause numerical underflow, and taking logarithms converts the product into a sum,

$$
\log\left(P(C)\prod_j P(x_j\mid C)\right)=\log P(C)+\sum_j\log P(x_j\mid C).
$$

Because the logarithm is strictly increasing, the maximizing class is unchanged,

$$
\hat C=\arg\max_C\left[\log P(C)+\sum_j\log P(x_j\mid C)\right],
$$

and this form is numerically much more stable. Several variants put this framework to different uses. Gaussian Naive Bayes models continuous features with a Gaussian likelihood inside each class,

$$
P(x_j\mid C)=\frac{1}{\sqrt{2\pi\sigma_{C,j}^{2}}}\exp\left(-\frac{(x_j-\mu_{C,j})^2}{2\sigma_{C,j}^{2}}\right),
$$

estimating the mean and variance separately for each feature and class. Multinomial Naive Bayes is commonly used for count data, especially word counts in document classification, and Bernoulli Naive Bayes models binary features such as whether a word is present or absent. The choice depends on the representation, and turning word counts into binary presence indicators, for example, discards frequency information.

Naive Bayes is efficient, needs relatively little training data, handles high-dimensional sparse features well, and offers a probabilistic interpretation, which makes it a strong baseline for text classification. Its central limitation is conditional independence. Correlated features can lead to related evidence being counted repeatedly, and the estimated probabilities can be poorly calibrated even when classification accuracy is good. Gaussian Naive Bayes may also be weakened when continuous features depart substantially from a Gaussian distribution. A high accuracy does not guarantee calibrated probabilities, because a model may choose the correct class while being systematically overconfident or underconfident.

*Decision trees*

A decision tree represents a prediction as a sequence of decisions. For instance, it might first ask whether annual income is greater than fifty thousand, then, depending on the answer, ask whether age is greater than thirty, and finally predict purchase or no purchase at a leaf. The structure can be read directly,

```text
Is annual income greater than 50,000?
├── Yes: Is age greater than 30?
│   ├── Yes: Predict Purchase
│   └── No:  Predict No Purchase
└── No: Predict No Purchase
```

Each internal node tests a feature, each branch represents an outcome, and each leaf contains a prediction, so the model is a hierarchy of learned rules. Unlike K nearest neighbours it does not compare a query against stored training examples, and unlike Naive Bayes it does not require conditional independence between features.

A tree is built by repeatedly partitioning the training data. At a node the algorithm evaluates candidate splits and asks which one produces child groups that are more homogeneous in their class labels, and entropy and Gini impurity are the common measures of that homogeneity. For a dataset $S$ with $m$ classes, entropy is

$$
H(S)=-\sum_{i=1}^{m}p_i\log_2(p_i),
$$

which for binary classification becomes

$$
H(S)=-p_{Yes}\log_2(p_{Yes})-p_{No}\log_2(p_{No}).
$$

A pure node has entropy zero, a balanced binary node has entropy one bit, and an uneven distribution lies between these values. By convention $0\log 0=0$.

*Entropy and information gain*

A split divides the parent set $S$ into child subsets $S_1,\ldots,S_r$, and the weighted entropy after splitting is

$$
H(S\mid A)=\sum_{j=1}^{r}\frac{|S_j|}{|S|}H(S_j),
$$

where the weights reflect the fraction of observations that land in each child. Information gain is the reduction in entropy,

$$
IG(S,A)=H(S)-H(S\mid A),
$$

and a greedy entropy-based tree chooses the candidate split with the largest information gain at the current node. As a worked example, suppose a parent node contains one hundred observations, fifty Yes and fifty No, so its entropy is

$$
H(S)=1.
$$

A candidate salary split produces two children of fifty observations each, with class distributions of forty to ten and ten to forty. Each child has the same eighty-twenty or twenty-eighty distribution, whose entropy is

$$
H(0.8,0.2)=-(0.8\log_2 0.8+0.2\log_2 0.2)\approx0.722.
$$

The weighted child entropy is then

$$
H(S\mid Salary)=0.5(0.722)+0.5(0.722)=0.722,
$$

so the information gain is

$$
IG(S,Salary)=1-0.722=0.278,
$$

which means the split reduces uncertainty by approximately 0.278 bits.

*Gini impurity*

Another common measure of impurity is

$$
Gini(S)=1-\sum_{i=1}^{m}p_i^2,
$$

which for binary classification simplifies to

$$
Gini(S)=1-p_{Yes}^2-p_{No}^2.
$$

A pure node has Gini impurity zero, while a balanced binary node has the maximum value of one half. For a candidate split the weighted impurity is

$$
Gini_{\text{split}}=\sum_j\frac{|S_j|}{|S|}Gini(S_j),
$$

and the preferred split minimizes this weighted child impurity, or equivalently maximizes the impurity reduction. Entropy and Gini impurity often produce similar trees, but they can rank candidate splits differently.

![Decision tree feature-space partitions](images/decision_tree_regions.png)

*Recursive axis-aligned splits divide the feature space into regions, each of which receives a prediction.*

*Growing and pruning a tree*

A typical construction is greedy. It starts with all training observations at the root, evaluates candidate features and thresholds, selects the split that most reduces impurity, and divides the observations into child nodes. It then repeats the process recursively for each child and stops when a stopping condition is reached, assigning each leaf a prediction that is commonly the majority class. For a continuous feature the candidate tests usually have the form $x_j\le t$ for some threshold $t$, while categorical features are split by category or by groups of categories depending on the algorithm. The process is greedy because it chooses the best immediate split rather than searching all possible complete trees, and globally optimal tree construction is computationally difficult.

A deep tree can continue splitting until very small groups or individual observations are isolated, achieving high training accuracy while learning noise rather than stable patterns. Several controls limit this. Maximum depth caps how tall the tree may grow, a minimum number of observations per split prevents tiny nodes from being divided further, a minimum number per leaf keeps leaves from becoming singletons, and a maximum number of leaves bounds the overall size. Cost-complexity pruning adds a penalty through scikit-learn's `ccp_alpha`. Pre-pruning stops growth during construction, while post-pruning grows a larger tree and then removes branches whose added complexity is not justified. A simplified cost-complexity objective is

$$
R_\alpha(T)=R(T)+\alpha|T|,
$$

where $R(T)$ measures tree risk, $|T|$ measures tree size, commonly the number of leaves, and $\alpha$ controls the complexity penalty.

*CART and instability*

CART stands for Classification and Regression Trees and commonly uses binary splits. For classification it traditionally uses Gini impurity, although implementations such as scikit-learn also support entropy and log-loss criteria, so it is incorrect to claim that every decision tree uses information gain or that CART must use entropy. For regression, splits usually reduce the variation in the target, often measured by squared error or variance.

A tree can be translated into readable rules and can capture nonlinear relationships and feature interactions without requiring feature scaling. Individual trees, however, can be unstable. A small change in the training data may change the root split, which changes the data passed to every downstream node, so the resulting structure may differ substantially. This high variance motivates ensemble methods such as Random Forests, which train many varied trees and aggregate their predictions, often reducing the variance of a single tree. Decision trees therefore need relatively little preprocessing, can represent nonlinear decision boundaries, and produce inspectable rules, but they are prone to overfitting and instability and often achieve weaker predictive performance than well-tuned ensembles. Some split criteria can also favour features with many possible split points or categories.

*Support vector machines*

A binary classifier partitions a feature space into regions and assigns each region to a class. When two classes are linearly separable, there is not just one hyperplane that separates them; there are infinitely many. A separating boundary by itself is therefore not enough to specify a good classifier, because a boundary that passes very close to the training observations may be sensitive to small changes in the sample. The support vector machine resolves this by selecting the separating hyperplane that maximizes the minimum distance to the training examples of either class. In two dimensions a hyperplane is simply a line, and in $d$ dimensions it is a $(d-1)$-dimensional hyperplane.

*The maximum margin principle*

A linear decision boundary is represented by

$$
w^\top x+b=0,
$$

where $x\in\mathbb{R}^d$ is a feature vector, $w$ is the normal vector to the hyperplane, and $b$ is the intercept. The classifier predicts using the sign of the decision function,

$$
f(x)=w^\top x+b,\qquad \hat y=\operatorname{sign}(f(x)).
$$

The perpendicular distance from a point $x$ to the hyperplane is

$$
d(x,H)=\frac{|w^\top x+b|}{\|w\|}.
$$

For labels $y_i\in\{-1,+1\}$, we choose a canonical scaling of $w$ and $b$ that places the closest examples exactly on the margin constraints,

$$
y_i(w^\top x_i+b)\geq 1.
$$

The two margin boundaries are then

$$
w^\top x+b=+1
\quad\text{and}\quad
w^\top x+b=-1,
$$

and the gap between them is $2/\|w\|$. Maximizing this margin is equivalent to minimizing $\|w\|$, which is conventionally written as the convex optimization problem

$$
\begin{aligned}
\min_{w,b}\quad & \frac{1}{2}\|w\|^2\\
\text{subject to}\quad & y_i(w^\top x_i+b)\geq 1,\quad i=1,\ldots,n.
\end{aligned}
$$

This is the hard-margin SVM, and it assumes that the training data can be separated perfectly by a straight boundary.

![Maximum-margin classifier showing the decision boundary, margins, and support vectors](images/maximum_margin.png)

*Support vectors*

Support vectors are the training examples that lie on or within the margin boundaries and therefore have a non-zero role in determining the fitted decision function. In the ideal hard-margin case they lie exactly on the margin. The optimal boundary is constrained by these examples, and observations far from the margin generally do not determine its position; removing such an observation often leaves the fitted boundary unchanged, whereas altering or removing a support vector can change the solution. This is where the name comes from. The machine is supported, or held in place, by a small set of training examples that sit near the boundary.

*Soft margins and imperfect separation*

Real datasets often overlap or contain noise, and requiring every training example to be correctly classified can produce an overly sensitive boundary or, in the worst case, no feasible solution at all. The soft-margin SVM relaxes this by introducing slack variables $\xi_i\geq 0$ that allow individual observations to violate the margin,

$$
\begin{aligned}
\min_{w,b,\xi}\quad &
\frac{1}{2}\|w\|^2+C\sum_{i=1}^{n}\xi_i\\
\text{subject to}\quad &
y_i(w^\top x_i+b)\geq 1-\xi_i.
\end{aligned}
$$

The parameter $C$ controls the trade-off between the two competing goals. A large $C$ penalizes violations more strongly and pushes the model toward fitting the training data, while a small $C$ permits more violations in exchange for a wider and more regularized margin. The soft-margin formulation is closely related to minimizing the hinge loss together with a regularization term, which is a useful way to see that the margin objective is a form of regularized fitting rather than an arbitrary geometric rule.

*Nonlinear boundaries and the kernel trick*

A straight hyperplane may not be able to separate the classes in the original feature space. A common illustration is a pair of concentric rings, where one class occupies the centre and the other surrounds it. No single line can divide these two groups,

![Concentric classes in the original two-dimensional feature space](images/nonlinear_original_space.png)

but a feature transformation $\phi(x)$ can map each input into another feature space where the same data becomes linearly separable. For the rings, adding a radial feature

$$
z=x_1^2+x_2^2
$$

can distinguish points near the centre from points farther away, because this quantity is small near the origin and large toward the outside. A linear separation in the transformed space then corresponds to a circular boundary back in the original space.

![The same data mapped through $z=x_1^2+x_2^2$; a straight boundary in the transformed space corresponds to a circle in the original space](images/kernel_trick.png)

What makes this practical is that many of the SVM calculations can be expressed entirely through inner products between training examples. Rather than explicitly constructing $\phi(x)$ and working in a potentially enormous feature space, a kernel computes the transformed-space inner product directly,

$$
K(x_i,x_j)=\phi(x_i)^\top\phi(x_j).
$$

This is the kernel trick. It lets the SVM behave as though it were using a rich transformed representation without ever storing all the transformed coordinates, and some kernels correspond to feature spaces of very high, even infinite, dimension. For a careful treatment of the positive definite and negative definite symmetric kernels behind this idea, see [this article on the kernel trick](https://medium.com/%40kujiy.fs/kernel-trick-positive-definite-symmetric-kernels-and-negative-definite-symmetric-kernels-119ece84b5d0).

Several kernels appear most often. The linear kernel uses the original feature space and gives a linear boundary,

$$
K(x,z)=x^\top z,
$$

while the polynomial kernel models interactions between features up to a degree controlled by $d$,

$$
K(x,z)=(\gamma x^\top z+r)^d.
$$

The radial basis function kernel, also called the Gaussian kernel, assigns high similarity to nearby points and low similarity to distant ones,

$$
K(x,z)=\exp(-\gamma\|x-z\|^2),
$$

and it can produce flexible, localized nonlinear boundaries.

![RBF kernel similarity decreases as distance from a reference point increases](images/rbf_similarity.png)

The parameter $\gamma$ controls the spatial scale of the RBF kernel. A large $\gamma$ produces narrow, highly local influence, while a small $\gamma$ produces broader influence, and excessive flexibility of this kind can lead to overfitting.

*Feature scaling for SVM*

The SVM optimization depends on dot products and, for distance-based kernels such as the RBF kernel, on distances. Features measured on very different numerical scales can dominate these calculations and distort the fitted boundary, so preprocessing is important. The same standardization used for K nearest neighbours applies here,

$$
x'_j=\frac{x_j-\mu_j}{\sigma_j},
$$

where $\mu_j$ and $\sigma_j$ are the training-set mean and standard deviation of feature $j$. The scaler must be fitted on the training data only and then applied unchanged to the validation and test data, because fitting it on the full dataset leaks information from the test set into training. A scikit-learn pipeline handles this ordering automatically.

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

svm = make_pipeline(
    StandardScaler(),
    SVC(kernel="linear")
)

svm.fit(X_train, y_train)
predictions = svm.predict(X_test)
```

*Reading an SVM scikit-learn example*

A minimal example fits a linear support vector classifier and reports its accuracy.

```python
from sklearn.svm import SVC

svm = SVC(
    kernel="linear",
    random_state=0
).fit(X_train, y_train)

print("Accuracy:", accuracy_score(y_test, svm.predict(X_test)))
```

Here `SVC` is scikit-learn's support vector classifier, and `kernel="linear"` specifies a linear decision function in the original feature space. The call `fit(X_train, y_train)` solves the SVM optimization problem using the training set, `predict(X_test)` assigns a class to each test example, and `accuracy_score` measures the fraction of test labels predicted correctly. An accuracy near ninety percent means that approximately ninety percent of the test examples were classified correctly. It does not mean that the margin is ninety percent, and it does not mean that individual predictions carry ninety percent confidence.

For a nonlinear model one can compare `kernel="poly"` and `kernel="rbf"`. The kernel choice and the parameters such as $C$ and $\gamma$ should be selected using a validation set or cross-validation rather than by repeatedly tuning against the test set, since tuning on the test set turns it into a second training set and gives an overly optimistic estimate of performance.

*Decisions and probabilities*

A standard SVM produces a decision score,

$$
f(x)=w^\top x+b
$$

for a linear model, or its kernel equivalent for a nonlinear model. The sign of this score gives the predicted class, and the magnitude is related to the distance from the boundary, but the score is not itself a probability. In scikit-learn, `SVC(probability=True)` enables probability estimates through an additional calibration procedure, but these estimates are not the native output of the maximum-margin objective and require extra computation. This contrasts with a probabilistic classifier such as logistic regression, which models a conditional class probability directly,

$$
P(y=1\mid x)=\frac{1}{1+\exp(-(w^\top x+b))}.
$$

The distinction is between learning a boundary through a margin-based objective and modeling class probabilities directly.

*Comparing the four algorithms*

| Property | KNN | Naive Bayes | Decision Tree | SVM |
|---|---|---|---|---|
| Core idea | Similar points have similar labels | Choose the most probable class given evidence | Recursively split data into homogeneous groups | Maximize the margin of a separating boundary |
| Learning style | Instance-based, lazy | Probabilistic, model-based | Rule-based, model-based | Margin-based, model-based |
| Main assumption | A distance measure captures useful similarity | Features are conditionally independent given class | Useful structure can be captured by recursive feature tests | A kernel captures the similarity needed for a separating boundary |
| Training cost | Very low; stores data | Usually low | Moderate; searches candidate splits | Moderate to high; solves an optimization problem |
| Prediction cost | Can be high | Usually low | Usually low | Usually low |
| Feature scaling | Usually important | Depends on variant | Usually unnecessary | Usually important |
| Nonlinear boundaries | Yes, via local neighborhoods | Possible but constrained by likelihood model | Yes, via recursive partitions | Yes, via kernels |
| Main risk | Curse of dimensionality and poor distance choice | Violated independence and probability miscalibration | Overfitting and high variance | Difficult kernel and hyperparameter selection; expensive training |

A useful mental model for a customer-purchase prediction task is to ask, for K nearest neighbours, what customers most similar to this one did; for Naive Bayes, which class is most probable given these characteristics; for a decision tree, which sequence of feature questions leads to the appropriate group; and for a support vector machine, where the boundary sits that best separates the classes with the widest margin. These are distinct views of predictive structure: geometric locality, probabilistic evidence, recursive rules, and maximum-margin separation.

The relationship between the methods clarifies their trade-offs. K nearest neighbours and support vector machines both live or die by the geometry of the feature space, which is why both are sensitive to scaling, but K nearest neighbours stores the training set and evaluates distances at prediction time while the SVM learns a compact decision function defined by its support vectors and can generalize well in high-dimensional spaces. Naive Bayes is the most efficient and the most explicitly probabilistic, at the cost of an assumption about independence that is often violated, and its probabilities are frequently miscalibrated. Decision trees are the most interpretable and need the least preprocessing, but a single tree is unstable and prone to overfitting, which is why ensembles such as Random Forests are often preferred in practice.

K nearest neighbours is a reasonable candidate when the dataset is moderate in size, the representation has meaningful geometry, and local neighbourhoods are informative. Naive Bayes is a strong baseline when training data are limited, features are high-dimensional and sparse, or fast probabilistic classification is useful, and it is especially common in text classification. Decision trees are useful when rule-based explanations matter, nonlinear interactions are expected, and minimal scaling or distributional assumptions are desired, and when predictive stability matters more than the interpretability of a single tree, ensemble methods are the natural next step. A support vector machine is a strong choice when a clear margin between classes exists, when the feature space is high-dimensional, or when a kernel can express the right notion of similarity, though its training and tuning can be demanding on large data. No algorithm is universally best, and selection should depend on validation performance, suitable metrics, computational constraints, and the consequences of different prediction errors.

*Implementing them with scikit-learn*

The examples share a common discipline: split the data before fitting any preprocessing step, and evaluate only on data not used for training or model selection. For K nearest neighbours, a pipeline keeps the scaler fitted on the training split,

```python
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = make_pipeline(
    StandardScaler(),
    KNeighborsClassifier(n_neighbors=5, weights="distance")
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, predictions))
```

The pipeline fits the scaler on training data and applies the same transformation to test data.

Gaussian Naive Bayes is direct to fit, and its probability estimates can be inspected separately from accuracy,

```python
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score

model = GaussianNB()
model.fit(X_train, y_train)

predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
```

Because `predict_proba` returns estimated class probabilities, their calibration should be evaluated separately from classification accuracy. For text counts, consider `MultinomialNB`, and for binary occurrence features, consider `BernoulliNB`.

A decision tree adds a few complexity controls and can be drawn for inspection,

```python
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import accuracy_score
import matplotlib.pyplot as plt

model = DecisionTreeClassifier(
    criterion="gini",
    max_depth=4,
    min_samples_leaf=5,
    random_state=42
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, predictions))

plt.figure(figsize=(14, 8))
plot_tree(
    model,
    feature_names=feature_names,
    class_names=class_names,
    filled=True,
    rounded=True
)
plt.show()
```

The depth and leaf-size constraints here are examples, not universal defaults, and should be selected using validation or cross-validation.

A support vector machine follows the same pipeline pattern, with the kernel and its parameters chosen on held-out data,

```python
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score

model = SVC(
    kernel="rbf",
    C=1.0,
    gamma="scale",
    random_state=42
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, predictions))
```

Here the choice between the linear, polynomial, and radial basis kernels, along with the values of $C$ and $\gamma$, should be made with validation or cross-validation rather than by tuning against the test set.

*Closing summary*

K nearest neighbours avoids fitting an explicit global model and predicts from the labels of nearby stored examples, so its central design choice is the geometry of the feature space. Naive Bayes estimates class priors and feature likelihoods and combines them using Bayes' theorem, and its efficiency comes from assuming that features are conditionally independent given the class. Decision trees repeatedly choose feature tests that reduce class impurity, producing a hierarchy of rules that partitions the feature space, but unconstrained growth can overfit and produce unstable structures. Support vector machines select the separating boundary that maximizes the margin, are defined by a small set of support vectors, tolerate overlap through soft margins controlled by $C$, and use kernels to obtain nonlinear boundaries without explicitly constructing transformed coordinates. Together these algorithms illustrate four foundational approaches to supervised learning: similarity-based inference, probabilistic inference, recursive rule induction, and margin-based separation.
