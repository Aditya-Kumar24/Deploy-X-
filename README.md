<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=2,3,12,20&height=220&section=header&text=DeployX&fontSize=70&fontAlignY=35&desc=Cloud%20IDE%20%26%20Open%20Source%20Tracker&descSize=18&descAlignY=55&fontColor=ffffff&animation=fadeIn" width="100%" />

<br/>

<img src="https://readme-typing-svg.herokuapp.com/?font=Fira+Code&weight=600&size=20&pause=1000&color=2F80ED&center=true&vCenter=true&width=600&lines=Seamless+GitHub+Integration;Write,+Compile,+and+Push+in+the+Cloud;Verify+Open+Source+Repositories;Next-Gen+Developer+Workflow" alt="Typing SVG" />

<br/>

<img src="https://img.shields.io/badge/Status-Production_Ready-success.svg?style=for-the-badge" alt="Status">
<img src="https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge" alt="License">
<img src="https://img.shields.io/badge/Backend-Django_REST-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Backend">
<img src="https://img.shields.io/badge/Frontend-React_Vite-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="Frontend">

</div>

---

## ⚡ Overview

**DeployX** is a comprehensive, cloud-native platform engineered for modern developers. It seamlessly bridges the gap between coding, contribution tracking, and version control. Featuring an integrated cloud-based IDE, DeployX empowers users to write, execute, and push code directly to GitHub without ever leaving the browser or needing a local development environment.

Whether you are auditing repositories, tracking your open-source journey, or spinning up a quick sandbox to test ideas, DeployX provides a robust, zero-friction developer experience.

---

## 🏗️ Core Architecture & Features

<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <h3>🔐 Secure Authentication & Sync</h3>
      <ul>
        <li><strong>GitHub OAuth:</strong> Single-click secure login linking your GitHub identity and repository metadata.</li>
        <li><strong>Automated Sync:</strong> Real-time mapping of user commits, pull requests, and repository permissions.</li>
        <li><strong>JWT Sessions:</strong> Secure, token-based state management across the full stack.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>💻 Cloud IDE Engine</h3>
      <ul>
        <li><strong>Multi-Language Execution:</strong> Compile Python, JS, TS, Java, C++, and Go instantly via the Paiza.io API integration.</li>
        <li><strong>Direct GitHub Push:</strong> Modify files in the browser and commit directly to specific remote branches.</li>
        <li><strong>Code Fetching:</strong> Pull live files from any public or private repository you own directly into the editor.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔍 Intelligent Repo Management</h3>
      <ul>
        <li><strong>Repo Verification Matrix:</strong> AI-driven "Health Scores" evaluating repositories based on stars, forks, license health, and issue resolution rates.</li>
        <li><strong>Bookmark System:</strong> Pin and organize high-priority repositories for rapid access.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>📊 Contribution Dashboard</h3>
      <ul>
        <li><strong>Data Visualization:</strong> Keep an eye on commits, PRs, and overall open-source impact.</li>
        <li><strong>Activity Timelines:</strong> Maintain granular logs of code executions, pushes, and verification audits.</li>
      </ul>
    </td>
  </tr>
</table>

---

## 🛠️ Technical Stack

<div align="center">

**Frontend Architecture**<br/>
<a href="https://skillicons.dev"><img src="https://skillicons.dev/icons?i=react,vite,js,tailwind,css&perline=6" /></a>

**Backend & Database**<br/>
<a href="https://skillicons.dev"><img src="https://skillicons.dev/icons?i=python,django,postgres,sqlite&perline=6" /></a>

**Integrations & Tooling**<br/>
<a href="https://skillicons.dev"><img src="https://skillicons.dev/icons?i=github,git,nodejs,postman&perline=6" /></a>

</div>

---

## 🚀 Installation & Setup

DeployX is built with a separated client-server architecture. You will need both the Django backend and the React frontend running simultaneously.

### 1. Initialize Workspace
```bash
git clone https://github.com/aditya-forge/Deploy-X-.git
cd Deploy-X-
```

### 2. Backend (Django REST Framework)
```bash
cd deploy-x-django
python -m venv .venv

# Activate Virtual Environment
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate

pip install -r requirements.txt

# Setup Database & Run Server
python manage.py migrate
python manage.py runserver
```

### 3. Frontend (React + Vite)
Open a new terminal window:
```bash
cd frontend
npm install
npm run dev
```

### 4. Environment Configuration
Create a `.env` file in the `deploy-x-django` directory and configure your GitHub OAuth keys:
```env
JWT_SECRET=your_super_secret_jwt_key
GITHUB_CLIENT_ID=your_github_oauth_client_id
GITHUB_CLIENT_SECRET=your_github_oauth_client_secret
```

---

## 🤝 Contributing & Open Source

DeployX thrives on community contributions. Whether it's optimizing the Django ORM queries, adding new language parsers to the IDE, or refining the React UI, your pull requests are welcome!

1. **Fork** the repository
2. **Clone** your fork (`git clone https://github.com/your-username/Deploy-X-.git`)
3. **Branch** off `main` (`git checkout -b feature/AmazingFeature`)
4. **Commit** your changes (`git commit -m 'feat: Add amazing feature'`)
5. **Push** to your branch (`git push origin feature/AmazingFeature`)
6. Open a **Pull Request**

---

## 👨‍💻 Author

<div align="center">

**Aditya Kumar**<br/>
*Software Engineer | Full-Stack Developer | Patent Holder*

<a href="https://github.com/aditya-forge">
  <img src="https://img.shields.io/badge/Aditya_Kumar-181717?style=for-the-badge&logo=github&logoColor=white" />
</a>

</div>
