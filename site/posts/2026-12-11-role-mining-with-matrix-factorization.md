---
title: "Role mining: what IAM can borrow from the Netflix Prize"
date: 2026-12-11
summary: Finding roles in messy access data is a biclique cover problem, and the matrix factorization tricks behind movie recommendations solve it surprisingly well.
tags: [iam, authorization, machine-learning]
image: /assets/img/role-mining-hero.png
image_alt: 'A users × permissions access matrix with three colored blocks of grants and two stray ones, shown as approximately equal to a users × roles matrix times a roles × permissions matrix.'
---

> **TLDR:** Roles cut the number of individual grants you have to request, approve and review, but in a real company you have to find them in messy access data. That is the minimum biclique cover problem, which is NP-hard, and the matrix factorization behind the Netflix Prize approximates it well. Non-negative matrix factorization (NMF) matches how access works, and on a noisy synthetic company of 60 users it recovered all three real roles without being told what they were. The math proposes roles; people who know the org still name them, tune the threshold and decide which leftover grants are legitimate.

In July 2025 I gave a talk at the OWASP Bay Area meetup about using machine learning to find roles in access data. This post is the written version, with a small example you can run yourself. ([Slides here](https://docs.google.com/presentation/d/1-ycXYQZCkUKhxCE5jdcms9oRUY0CNpWr/edit?usp=sharing).)

*Everything here is based on public research and synthetic data. Nothing comes from any current or past employer.*

## The problem: too many edges

Start with the simplest picture of access control: users on one side, permissions on the other, and a line for every grant.

![Seven users connected directly to six permissions, with lines crossing everywhere](/assets/img/role-mining/direct-grants.png)

With 7 users and 6 resources you can already have up to 42 individual grants (users × resources). Every one of them is something someone had to request, approve, review, and eventually revoke. That's what makes onboarding slow, offboarding risky, and access reviews painful. It's also what auditors look at: SOX Section 404, HIPAA, PCI DSS (requirements 7.2.1 and 7.2.2), NIST SP 800-53 and FedRAMP all expect you to show who has access to what, and why.

Roles fix this by adding a layer in the middle. Instead of granting a new hire eight resources, you give them one or two roles. Fewer requests, a cleaner mapping to job responsibilities, and a review process that's about "should Alice be an SRE?" instead of 40 line items.

![The same users and permissions with three roles in the middle and far fewer lines](/assets/img/role-mining/roles.png)

The hard part is the obvious question: **what should the roles be?** In a real company the access data already exists, and it's messy. Role mining is the job of finding good roles in it.

## What counts as a "permission"

The technique doesn't care much what a permission is. It can be:

- an IAM entitlement or an Active Directory group,
- a feature inside an application,
- a microservice endpoint.

For microservices it's useful to make the permission a tuple of attributes, for example `(region, service, endpoint, method, namespace)`. A permission like `(us-west-2, billing, /invoices, GET, team-a)` is just one more column. If your policy needs more context, add more attributes to the tuple.

![Roles mapping users to microservice permission tuples such as (microservice1, READ, url_1)](/assets/img/role-mining/microservice-tuples.png)

## Roles are bicliques

Look at the user–permission picture as a graph. It's **bipartite**: the vertices split into two groups (users and permissions), and edges only go between the groups.

Now find a set of users who *all* have *every* permission in some set. In graph terms that's a **biclique**: a fully connected block of users and permissions, like a fully connected layer in a neural network.

![A bipartite graph of users and permissions with one biclique highlighted in pink](/assets/img/role-mining/biclique.png)

That block is exactly a role. Replace all its edges with a single role node: each user gets one edge to the role, and the role gets one edge to each permission. Three users and two permissions go from 6 edges to 5, and the savings grow fast with bigger blocks.

![A biclique of three users and two permissions replaced by a single role node](/assets/img/role-mining/biclique-to-role.png)

So "find the fewest roles that explain everyone's access" becomes a known graph problem: the **minimum biclique cover**. Cover every edge using as few bicliques as possible. Unfortunately it's NP-hard, so for real data you want good approximations, not exact answers.

![Every edge of the graph covered by three colored bicliques](/assets/img/role-mining/min-biclique-cover.png)

## The Netflix Prize connection

From 2006 to 2009 Netflix offered $1 million to anyone who could beat its movie recommendation system by 10%. Among the techniques that dominated the competition was matrix factorization.

The idea: take the big, sparse **users × movies** ratings matrix and approximate it as the product of two much smaller matrices:

- **users × genres**: how much each user likes each hidden "genre",
- **genres × movies**: how much each movie belongs to each genre.

The genres aren't labeled ahead of time. The algorithm discovers them from the ratings.

Swap the nouns and it's role mining:

| Netflix Prize | Role mining |
|---|---|
| users × movies ratings | users × permissions access matrix |
| user's taste for each genre | user's membership in each role |
| movie's fit to each genre | permission's fit to each role |
| strength of each genre | importance of each role |

## Which algorithm

A few families work well:

- **SVD** (singular value decomposition) was the famous one in the Netflix Prize. It allows negative values, which is awkward for access: a user can't have "negative membership" in a role.
- **NMF** (non-negative matrix factorization) is like SVD but forces every factor to be zero or positive. That matches how access works, so it's my default.
- **K-modes** clustering suits binary data directly, and **KNN** suits numeric factors.
- **Clustering and logistic PCA** give similar results on IAM data and are worth trying.

## A small example

Here's NMF on a synthetic company with three real roles (engineer, SRE, people ops). Each of 60 users gets one or two roles, and I add noise: some users get a stray one-off grant, and some are missing a grant they should have. That's what real access data looks like.

```python
import numpy as np
from sklearn.decomposition import NMF

rng = np.random.default_rng(7)

permissions = [
    "repo:read", "repo:write", "ci:run",            # engineering
    "k8s:read", "k8s:deploy", "pager:ack",          # on-call / SRE
    "hr:read", "payroll:read", "payroll:approve",   # people ops
]
true_roles = {
    "engineer": [0, 1, 2],
    "sre":      [0, 3, 4, 5],
    "people":   [6, 7, 8],
}

# 60 synthetic users, each with 1-2 roles, plus some noise
rows = []
for _ in range(60):
    perms = set()
    for role in rng.choice(list(true_roles), size=rng.integers(1, 3), replace=False):
        perms |= set(true_roles[role])
    if rng.random() < 0.15:                       # a stray one-off grant
        perms.add(int(rng.integers(len(permissions))))
    if rng.random() < 0.10 and len(perms) > 1:    # a missing grant
        perms.discard(next(iter(perms)))
    row = np.zeros(len(permissions))
    row[list(perms)] = 1
    rows.append(row)
A = np.array(rows)                                # users x permissions, 0/1

model = NMF(n_components=3, init="nndsvda", max_iter=2000, random_state=0)
W = model.fit_transform(A)                        # users x roles
H = model.components_                             # roles x permissions

for k, weights in enumerate(H):
    members = [permissions[j] for j in np.where(weights > 0.5 * weights.max())[0]]
    print(f"role {k}: {members}")

err = np.linalg.norm(A - W @ H) / np.linalg.norm(A)
print(f"relative reconstruction error: {err:.2f}")
```

Output:

```text
role 0: ['repo:read', 'k8s:read', 'k8s:deploy', 'pager:ack']
role 1: ['hr:read', 'payroll:read', 'payroll:approve']
role 2: ['repo:read', 'repo:write', 'ci:run']
relative reconstruction error: 0.21
```

All three roles come back, including `repo:read` showing up in both the engineer and SRE roles, even though the algorithm was never told what the roles were and the data was noisy.

`W` is just as useful. Each row says how strongly a user matches each role, so a user whose access isn't well explained by any role is a good candidate for an access review.

## Making it work on real data

The toy example is clean. Real data needs a few more decisions:

- **Choosing the number of roles.** Try a range and watch the reconstruction error. Past a certain point, extra roles only explain noise.
- **The threshold.** Turning NMF's continuous weights into yes/no role membership needs a cutoff. I used half of each role's top weight here. Tune it with the people who own the access.
- **The leftovers.** Grants the roles don't explain are the interesting part: one-off exceptions, stale access, or a role nobody has named yet.
- **Humans in the loop.** The math proposes roles. Someone who knows the org still has to name them, sanity-check them, and decide which exceptions are legitimate.

At the meetup I demoed this as a small Streamlit app where you could load an access matrix, pick the number of roles, and see the roles and outliers update live. It's a nice way to get role owners to engage with the results.

## References

- A. Ene, W. Horne, N. Milosavljevic, P. Rao, R. Schreiber, R. Tarjan, *Fast Exact and Heuristic Methods for Role Minimization Problems*, SACMAT 2008.
- M. Frank, I. Molloy, *Role Mining*, 17th ACM Conference on Computer and Communications Security (CCS).
- X. Amatriain, [lessons from the Netflix Prize and Netflix recommendations](https://www.slideshare.net/slideshow/xavier-amatriain-dir-algorithms-netflix-m-lconf-2013/28431872), MLconf 2013.
