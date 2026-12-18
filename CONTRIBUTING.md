# Contributing to CAPTAIN Robotics

Thank you for your interest in contributing to **CAPTAIN Robotics**! These lightweight guidelines apply across all repositories in this organization.

---

## 1. Workflow (GitHub Flow)

1. **Keep `main` clean and runnable**: Avoid pushing broken or work-in-progress commits directly to `main`.
2. **Create a dedicated branch**:
   ```bash
   git checkout -b feat/your-feature-name
   git checkout -b fix/issue-description
   git checkout -b docs/update-readme
   ```
3. **Write clear commit messages** (lightweight Conventional Commits recommended, e.g., `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`):
   ```bash
   git commit -m "feat: add dexterous hand retargeting module"
   ```
4. **Open a Pull Request**: Review your diff to make sure no secrets or large binary files were staged before requesting a review or merging.

---

## 2. Core Public-Repository Rules

1. **No secrets or sensitive data**: Never commit internal server IPs/ports, passwords, SSH private keys, API keys/tokens, unredacted privacy data, or confidential project material. See [`SECURITY.md`](./SECURITY.md).
2. **No large binary files in Git**: Keep tracked files under **10 MB**. Host model weights, datasets, rosbags, and videos on Hugging Face Hub, ModelScope, or GitHub Releases, and provide a download script in `README.md`.
3. **Reproducibility first**: Every public research repository should include clear environment setup instructions, a clean `.gitignore`, an open-source `LICENSE`, and at least one minimal runnable command.

---

## 3. Repository Conventions

- **Naming**: Use concise paper acronyms for publication repositories (e.g., `OmniManip`, `RAVEN`) with `[Venue Year]` in the repository description; use `kebab-case` (e.g., `lab-sim-envs`, `awesome-xxx`) or standard ROS/Python `snake_case` for shared stacks and tools.
- **License**: Include a `LICENSE` file in the repository root (MIT License is recommended by default unless third-party dependencies require otherwise).
- **Topics**: Add 3–5 descriptive GitHub Topics (e.g., `robotics`, `embodied-ai`, `manipulation`, `locomotion`, `dexterous-hand`) and a concise one-line description.
