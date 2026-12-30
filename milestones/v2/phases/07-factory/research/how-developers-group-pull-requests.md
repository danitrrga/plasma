# How developers group work into pull requests

A short web search, made on 2026-12-30. "PR" means pull request. Google says "CL" and the Linux kernel says "patch".

## 1. What guides say: size, and what belongs together

- Google: "the right size for a CL is one self-contained change", one that "addresses just one thing". "100 lines is usually a reasonable size", "1000 lines is usually too large". Spread counts too: 200 lines in 50 files is usually too large. Reviewers may reject a change only because it is too large. ([Google](https://google.github.io/eng-practices/review/developer/small-cls.html))
- Google: refactoring usually goes in a separate CL from features and fixes; small cleanups, such as renaming a local variable, may stay inside. Deleting whole files and trusted automatic refactors may be large. ([same](https://google.github.io/eng-practices/review/developer/small-cls.html))
- Linux kernel: "Separate each logical change into a separate patch". One change across many files stays in one patch. Bug fixes and performance work are split. A series may hold dependent patches, and the kernel must build after each. ([kernel](https://docs.kernel.org/process/submitting-patches.html))
- Kubernetes: unrelated changes go in a different PR. "We'd rather have 100 small, obvious pull requests than 10 unreviewable monoliths", and every PR should be useful on its own. ([Kubernetes](https://raw.githubusercontent.com/kubernetes/community/master/contributors/guide/pull-requests.md))
- GitHub: split a large change into PRs "that each serve one purpose". ([GitHub](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/getting-started/helping-others-review-your-changes))

## 2. Several issues or fixes in one PR

For grouping:
- The unit in these guides is one logical change, not one issue. One change to many files belongs together. ([kernel](https://docs.kernel.org/process/submitting-patches.html))
- Kubernetes asks people not to send trivial typo PRs, and to fix a whole file and submit "all the fixes at once". ([Kubernetes](https://raw.githubusercontent.com/kubernetes/community/master/contributors/guide/pull-requests.md))
- GitHub lets one PR close several issues: `Resolves #10, resolves #123`. This shows it is supported, not that it is advised. ([GitHub](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue))
- Dependency updates are grouped to cut noise and to keep review time for the risky ones (see section 4).

Against grouping:
- Mixed changes are common: a thesis found 47% of 640 PRs from 8 Java projects "tangled". Seen only through a search summary ([search hit](https://core.ac.uk/download/483413378.pdf)).
- Controlled experiment, 28 developers, 2018-2019: splitting mixed changes gave fewer wrongly reported issues. It did **not** change how many defects were found or how well reviewers understood the reason for the change. ([paper](https://arxiv.org/abs/1805.10978))
- Renovate: a grouped PR breaks the build more often, it takes longer to find which update did it, and one failure holds back all the others. ([Renovate](https://docs.renovatebot.com/noise-reduction/))
- Kubernetes: with unrelated fixes in the diff, "your reviewer won't see the forest for the trees". ([Kubernetes](https://raw.githubusercontent.com/kubernetes/community/master/contributors/guide/pull-requests.md))

## 3. Measured numbers

| Number | Who, when, how far to trust it | Link |
|---|---|---|
| Review at most 200-400 lines at a time; under 500 lines per hour; performance drops after about 60 minutes | SmartBear, a vendor of review tools. Cisco team, 10 months, 2500 reviews. **Old** (the paper read is marked 2012; the study is earlier) | [paper](https://www.slideshare.net/slideshow/wp-cc11bestpracticesofpeercodereview/30489366), [summary](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/) |
| More files, lower share of useful review comments; the drop is noticeable from 20 changed files | Microsoft researchers, 2015 | [paper](https://www.microsoft.com/en-us/research/wp-content/uploads/2015/05/PID3556473.pdf) |
| Median change 24 lines; about 90% touch fewer than 10 files. First feedback: under 1 hour for small changes, about 5 hours for very large ones | Google, 9 million changes, 2014-2016. Describes one company | [paper](https://sback.it/publications/icse2018seip.pdf) |
| PR size does **not** relate to time to merge | University researchers, 2022: 845,316 GitHub PRs and 401,790 Gerrit and Phabricator reviews. Measures speed, not quality | [paper](https://arxiv.org/abs/2203.05045) |
| "Elite" PR size under 100 lines changed; over 228 "needs focus" (75th percentile) | LinearB, a vendor, 2026 report, 8.1 million PRs, 4,813 teams. These are ranks among teams, not a proven quality limit | [report](https://assets.linearb.io/image/upload/v1765300694/resources/LinearB_2026_Software_Engineering_Benchmarks_Report.pdf) |

## 4. Tools, bots and agents

- Dependabot groups: one PR for updates matched by name, type or version level, for example minor and patch together and major ones alone. It warns that `"*"` may open a large PR. ([GitHub](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/optimizing-pr-creation-version-updates))
- Renovate groups: groups related packages (same monorepo) by default, and says "Sometimes you are better off getting a single PR per dependency!" ([Renovate](https://docs.renovatebot.com/noise-reduction/))
- Merge queue: batches **PRs**, not issues. It tests them together in merge order; a failing one is removed and the rest are tested again. ([GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue))
- Stacked PRs: a chain of small dependent PRs for one large change, merged from the bottom up, all or part. ([GitHub](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs))
- Copilot cloud agent: wants a clear problem, acceptance criteria and the files to change; avoid "complex and broadly scoped", ambiguous or security-sensitive tasks. Send review comments as one review, not one by one. ([GitHub](https://docs.github.com/en/copilot/tutorials/cloud-agent/get-the-best-results))
- Devin: tasks of about three hours or less; carve out independent tasks and run them in parallel. It states no PR size rule on that page. ([Devin](https://docs.devin.ai/essential-guidelines/when-to-use-devin))

## Limits

- Sources are about people reviewing people's changes, except the two agent pages. None measures a reviewed PR written by an agent with nobody watching.

## Unproven

- No source read gives a rule or a measurement for "several **similar** issues in one PR". Sections 1 and 2 are the nearest evidence.
- No study read compares defects that escape from grouped PRs and from single-issue PRs.
- The tangling thesis (47%) was not opened.
- Stacked PRs release status: the page read states none. Search summaries disagreed (private or public preview).
- Could not look at the article on the Cisco study at agileconnection.com: it redirects to another site's front page. The study's year was not checked.
- Not searched: Claude Code and Codex guidance on task size per PR; Graphite's size data.
