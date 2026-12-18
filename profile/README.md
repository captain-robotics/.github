<!-- Logo / Banner 占位区：定稿后取消下方注释即可在主页顶部展示 -->
<!--
<p align="center">
  <img src="./banner.png" alt="Captain Robotics Banner" width="100%">
</p>
-->

<h1 align="center">CAPTAIN Robotics</h1>

<p align="center">
  <b>Embodied AI &amp; Robotics Research Group</b><br/>
  School of Artificial Intelligence, Wuhan University &nbsp;|&nbsp; 武汉大学人工智能学院
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Focus-Embodied%20AI-0A66C2?style=flat-square" alt="Embodied AI"/>
  <img src="https://img.shields.io/badge/Planning-Task%20%26%20Motion-2E7D32?style=flat-square" alt="Planning"/>
  <img src="https://img.shields.io/badge/Manipulation-Mobile%20%26%20Generalist-6A1B9A?style=flat-square" alt="Manipulation"/>
  <img src="https://img.shields.io/badge/Locomotion-Whole--Body%20Control-D84315?style=flat-square" alt="Locomotion & Control"/>
  <img src="https://img.shields.io/badge/Dexterous-Hand%20Control-00838F?style=flat-square" alt="Dexterous Hands"/>
</p>

<p align="center">
  <a href="https://github.com/captain-whu"><img src="https://img.shields.io/badge/CAPTAIN--WHU-Ecosystem-181717?style=flat-square&logo=github" alt="CAPTAIN-WHU"/></a>
  <a href="mailto:ji.wu@whu.edu.cn"><img src="https://img.shields.io/badge/Contact-ji.wu%40whu.edu.cn-EA4335?style=flat-square&logo=gmail&logoColor=white" alt="Email"/></a>
</p>

---

## About Us / 关于我们

**CAPTAIN Robotics** is the Embodied AI and Robotics research group at the **School of Artificial Intelligence, Wuhan University** (part of the [CAPTAIN](https://github.com/captain-whu) research ecosystem). We build generalizable, physically grounded intelligence for real-world robots — bridging high-level reasoning and planning with dexterous manipulation and agile whole-body control.

**CAPTAIN Robotics** 隶属于**武汉大学人工智能学院**（[CAPTAIN](https://github.com/captain-whu) 科研体系），聚焦**具身智能（Embodied AI）**核心前沿，致力于打通从高层任务规划、通用灵巧操作到全身运动控制的完整机器人智能闭环，并持续向学术界与开源社区分享代码、模型与系统工具。

---

## Research Pillars / 核心研究方向

| Pillar | Direction | Key Research Topics |
| :--- | :--- | :--- |
| 🧠 **规划** | **Planning** | Embodied Task & Motion Planning (TAMP), Vision-Language Reasoning, World Models, Long-Horizon Decision Making |
| 🦾 **操作** | **Manipulation** | Generalizable Object Manipulation, Mobile & Bimanual Manipulation, Vision-Language-Action (VLA) Policies |
| 🦿 **运控** | **Locomotion & Control** | Whole-Body Control (WBC), Agile Legged & Wheeled-Legged Locomotion, Reinforcement Learning & Sim-to-Real Transfer |
| 🖐️ **灵巧手** | **Dexterous Hands** | Multi-Finger Dexterous Grasping, In-Hand Manipulation, Tactile & Force-Aware Control, Human-to-Robot Retargeting |

```mermaid
flowchart LR
    ENV["Physical World & Simulation"] --> PERC["Multimodal Perception & World Representation"]
    PERC --> PLAN["Planning (Task, Motion & Long-Horizon Reasoning)"]
    PLAN --> MANIP["Manipulation (Generalist & Mobile Policies)"]
    PLAN --> LOCO["Locomotion & Control (Whole-Body Control)"]
    MANIP --> DEX["Dexterous Hands (Fine-Grained Contact & Grasp)"]
    LOCO --> EXEC["Real-World & Sim-to-Real Deployment"]
    DEX --> EXEC
    EXEC -. "Closed-Loop Feedback" .-> ENV
```

---

## Faculty / 指导教师

- **叶晓青 (Xiaoqing Ye)** — School of Artificial Intelligence, Wuhan University
- **黄青虬 (Qingqiu Huang)** — School of Artificial Intelligence, Wuhan University
- **夏桂松 (Gui-Song Xia)** — School of Artificial Intelligence, Wuhan University

---

## Open-Source Roadmap / 开源规划

We are actively organizing and releasing open-source repositories across our core Embodied AI tracks:

- [ ] **Embodied Planning & World Models**: Benchmarks, reasoning frameworks, and task-and-motion planning toolkits
- [ ] **Manipulation & Dexterous Hands**: Reproducible manipulation policies, dexterous hand control stacks, and evaluation suites
- [ ] **Locomotion & Sim-to-Real Infrastructure**: Whole-body control baselines, simulation environments, and hardware interfaces
- [ ] **Curated Surveys & Resources**: Open reading lists and reproducible starter repositories for the robotics community

---

## Contributing & Contact / 交流与加入我们

- **Prospective Students & Collaborators**: We welcome motivated Ph.D., Master's, and undergraduate students, as well as academic/industry collaborators interested in Embodied AI and Robotics. Please reach out to **`ji.wu@whu.edu.cn`**.
- **Open-Source Collaboration**: See our organization-wide [`CONTRIBUTING.md`](https://github.com/captain-robotics/.github/blob/main/CONTRIBUTING.md) and [`SECURITY.md`](https://github.com/captain-robotics/.github/blob/main/SECURITY.md).
