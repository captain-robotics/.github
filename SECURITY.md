# Security Policy

All repositories under **CAPTAIN Robotics** (`captain-robotics`) are public by default. All members and contributors must follow these security guidelines.

---

## 1. Strictly Prohibited in Public Repositories

- Credentials and secrets: API keys (OpenAI, Hugging Face, WandB, cloud AK/SK), GitHub tokens, SSH/TLS private keys (`id_rsa`, `*.pem`, `*.key`).
- Internal infrastructure details: real internal server IPs, non-public ports, VPN configs, shared passwords, or internal management URLs.
- Restricted or sensitive data: unredacted images/videos containing personal privacy data, proprietary partner code, or confidential materials prior to release.

> Store local credentials in environment variables or untracked `.env` files listed in `.gitignore`. Only commit sanitized placeholder templates (e.g., `.env.example`).

---

## 2. Accidental Secret Leak Response

**Removing a secret in a follow-up commit does NOT erase it from Git history.** If a credential is pushed by mistake:

1. **Revoke and rotate immediately**: Treat any pushed key or token as compromised within seconds — invalidate it on the provider platform first.
2. **Purge Git history**: Contact an organization owner to scrub the file from full Git history using [`git-filter-repo`](https://github.com/newren/git-filter-repo) and force-push the cleaned history.

---

## 3. Reporting a Vulnerability

If you discover a security vulnerability or an accidental credential/data exposure in any `captain-robotics` repository, please **do not** disclose sensitive details in a public Issue. Report it privately via GitHub's **Security → Report a vulnerability** feature or email **`ji.wu@whu.edu.cn`**.
