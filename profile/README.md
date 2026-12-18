<!-- Banner placeholder: uncomment once the banner image is finalized -->
<!--
<p align="center">
  <img src="https://raw.githubusercontent.com/captain-robotics/.github/main/profile/banner.png" alt="CAPTAIN Robotics Banner" width="100%">
</p>
-->

<h1 align="center">CAPTAIN Robotics</h1>

<p align="center">
  <b>Embodied AI &amp; Robotics Research Group</b><br/>
  School of Artificial Intelligence, Wuhan University
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Focus-Embodied%20AI-0A66C2?style=flat-square" alt="Embodied AI"/>
  <img src="https://img.shields.io/badge/Planning-Task%20%26%20Motion-2E7D32?style=flat-square" alt="Planning"/>
  <img src="https://img.shields.io/badge/Manipulation-Generalist%20%26%20Mobile-6A1B9A?style=flat-square" alt="Manipulation"/>
  <img src="https://img.shields.io/badge/Locomotion-Whole--Body%20Control-D84315?style=flat-square" alt="Locomotion & Control"/>
  <img src="https://img.shields.io/badge/Dexterous-Hand%20Control-00838F?style=flat-square" alt="Dexterous Hands"/>
</p>

<p align="center">
  <a href="http://www.captain-whu.com/en/"><img src="https://img.shields.io/badge/Website-CAPTAIN%20Lab-0052CC?style=flat-square" alt="CAPTAIN Website"/></a>
  <a href="https://github.com/captain-whu"><img src="https://img.shields.io/badge/GitHub-CAPTAIN--WHU-181717?style=flat-square&logo=github" alt="CAPTAIN-WHU"/></a>
  <a href="mailto:ji.wu@whu.edu.cn"><img src="https://img.shields.io/badge/Contact-ji.wu%40whu.edu.cn-EA4335?style=flat-square&logo=gmail&logoColor=white" alt="Contact"/></a>
</p>

---

## About Us

**CAPTAIN Robotics** is the Embodied AI and Robotics research group at the **School of Artificial Intelligence, Wuhan University**, part of the [CAPTAIN](http://www.captain-whu.com/en/) research group ([`captain-whu`](https://github.com/captain-whu)). We aim to build generalizable, physically grounded intelligence for real-world robots — bridging high-level reasoning and task planning with agile whole-body locomotion and dexterous manipulation.

---

## Research Pillars

| Area | Key Research Topics |
| :--- | :--- |
| **Planning** | Embodied Task & Motion Planning (TAMP), Vision-Language Reasoning, World Models, Long-Horizon Decision Making |
| **Manipulation** | Generalizable Object Manipulation, Mobile & Bimanual Manipulation, Vision-Language-Action (VLA) Policies |
| **Locomotion & Control** | Whole-Body Control (WBC), Agile Legged & Wheeled-Legged Locomotion, Reinforcement Learning & Sim-to-Real Transfer |
| **Dexterous Hands** | Multi-Finger Dexterous Grasping, In-Hand Manipulation, Tactile & Force-Aware Control, Human-to-Robot Retargeting |

```mermaid
flowchart LR
    ENV["Physical World & Simulation"] --> PERC["Multimodal Perception & World Models"]
    PERC --> PLAN["Planning (Task, Motion & Reasoning)"]
    PLAN --> MANIP["Manipulation (Generalist & Mobile Policies)"]
    PLAN --> LOCO["Locomotion & Control (Whole-Body Control)"]
    MANIP --> DEX["Dexterous Hands (Fine-Grained Contact & Grasp)"]
    LOCO --> EXEC["Sim-to-Real & Real-World Deployment"]
    DEX --> EXEC
    EXEC -. "Closed-Loop Feedback" .-> ENV
```

---

## Faculty

- **Xiaoqing Ye** — School of Artificial Intelligence, Wuhan University
- **Qingqiu Huang** — School of Artificial Intelligence, Wuhan University
- **Gui-Song Xia** — School of Artificial Intelligence, Wuhan University

---

## Open-Source Roadmap

We are actively preparing and releasing open-source code, benchmarks, and software stacks across our core Embodied AI directions:

- [ ] **Embodied Planning & World Models**: Benchmarks, reasoning frameworks, and task-and-motion planning toolkits
- [ ] **Manipulation & Dexterous Hands**: Reproducible manipulation policies, dexterous hand control stacks, and evaluation suites
- [ ] **Locomotion & Sim-to-Real Infrastructure**: Whole-body control baselines, simulation environments, and hardware interfaces
- [ ] **Curated Resources**: Open reading lists and reproducible starter repositories for the robotics community

---

## Join Us & Contact

- **Prospective Students & Collaborators**: We welcome motivated Ph.D., Master's, and undergraduate students, as well as academic and industry collaborators interested in Embodied AI and Robotics. Feel free to reach out at **`ji.wu@whu.edu.cn`**.
- **Community & Guidelines**: Please review our organization-wide [`CONTRIBUTING.md`](https://github.com/captain-robotics/.github/blob/main/CONTRIBUTING.md) and [`SECURITY.md`](https://github.com/captain-robotics/.github/blob/main/SECURITY.md).
