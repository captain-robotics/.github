# 实验室 GitHub 协作规范（精简版）

欢迎向 **Captain Robotics** 开源组织贡献代码与文档！本规范遵循**“简单、实用、易坚持”**的原则，自动适用于本组织下的所有仓库。

---

## 1. 极简工作流（GitHub Flow）

1. **保持 `main` 分支可用**：尽量不要直接把半成品或破坏性改动推到 `main`。
2. **开分支开发**：
   ```bash
   git checkout -b feat/your-feature-name   # 新功能
   git checkout -b fix/issue-description    # Bug 修复
   git checkout -b docs/update-readme       # 文档更新
   ```
3. **小步提交，写清意图**（推荐前缀：`feat:` / `fix:` / `docs:` / `refactor:` / `chore:`）：
   ```bash
   git commit -m "feat: add URDF loader for mobile manipulator"
   ```
4. **通过 Pull Request（PR）合并**：提交 PR 后，请先自查 Diff 确认没有误传大文件或敏感信息，再请组内成员 Review 或合并。

---

## 2. 全公开组织 3 条底线红线

1. **零敏感信息**：严禁提交任何内网 IP/端口、账号密码、SSH 私钥、API Key、未脱敏隐私数据或涉密横向代码。详见 [`SECURITY.md`](./SECURITY.md)。
2. **零大文件进 Git**：单个文件不要超过 **10MB**（模型权重、数据集、Rosbag、视频请放 Hugging Face / ModelScope / GitHub Releases，在 README 提供下载脚本）。
3. **代码可复现**：新建项目或论文开源时，根目录应包含清晰的环境依赖说明、`.gitignore` 与至少一条最小可运行命令。

---

## 3. 新建仓库约定

- **命名**：论文仓推荐直接使用论文简称（如 `OmniManip`、`RAVEN`），并在 Description 开头加 `[Venue Year]` 标签；公共文档/仿真/工具仓使用小写短横线（如 `lab-sim-envs`、`awesome-xxx`）或 ROS/Python 生态下划线（如 `ros_torch_utils`）。
- **协议**：公开项目请在根目录包含 `LICENSE`（实验室科研代码默认推荐 MIT License，如依赖 GPL/商业限制组件请与导师确认）。
- **标签**：创建后请在仓库右侧添加 3–5 个 Topics（如 `robotics`, `embodied-ai`, `paper-code`, `lab-infra`）与清晰的一句话 Description。
