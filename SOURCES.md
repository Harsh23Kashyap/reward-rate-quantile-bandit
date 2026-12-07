# Sources

All accessed 2026-12-02.

- Paper: Muhang Tian and Sherry Yang, "Reward-rate Policy Gradient for Efficient Machine Learning Engineering Agents", arXiv 2609.36393v1 (2026-09-28). https://arxiv.org/abs/2609.36393. PDF sha256 b226091bcdbd92828feba616b90cd4efac40e02cfd532dfd900cce866cbe9f2a, 49 pages. arXiv license not recorded in this stage. Used for the method, the bandit evaluation and its numbers.
- Paper LaTeX source: https://arxiv.org/e-print/2609.36393v1. Used to read the bandit sections and appendix as text.
- Code: https://github.com/MuhangTian/Reward-rate-Policy-Gradient at commit 10f388b83dea83c13e8c5e6a307f4ddae2994fae. No license file and no license statement in the README, so it is used only in private/. Files read: `bandit/run_small_context.py`, `bandit/ctx_agents.py` (lines 1 to 40 and 158 to 272), `bandit/ctx_envs.py` (function outline and imports), `mlebench/verl/utils/reward_rate_niw.py` (imports and header), `README.md`, `requirements.txt`, `bandit/sbatch_small_context.sbatch`. Used to plan and probe the reduced bandit run.
- Project page: https://muhang-tian.com/reward-rate/. Used for the author list, affiliation and the arXiv and code links.
- Professor homepage: https://sherryy.github.io/ and https://sherryy.github.io/assets/bio.txt. Used for the paper list. Its news item for Reward-Rate Policy Gradient links to arXiv 2609.18435, which the arXiv API returns as a different paper (WetRobo); the correct identifier 2609.36393 comes from the project page and the code README.
- NYU Computer Science faculty directory: https://cs.nyu.edu/dynamic/people/faculty/. Used to confirm the title and department.
- Python packages for the probe: numpy 2.4.6 (BSD-3-Clause) and scipy 1.17.1 (BSD-3-Clause) from PyPI, the versions pinned in the repository's requirements.txt.
