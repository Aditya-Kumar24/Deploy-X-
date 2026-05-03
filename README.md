# 🚀 DeployX Platform

<div align="center">
  <img src="https://img.shields.io/badge/Status-Active-success.svg" alt="Status">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/Framework-Django_|_React-black?logo=django&logoColor=white" alt="Framework">
  <img src="https://img.shields.io/badge/DB-SQLite_|_PostgreSQL-blue?logo=sqlite&logoColor=white" alt="Database">
</div>

<p align="center">
  <strong>The Ultimate Open Source Contribution Tracker & Cloud IDE</strong>
</p>

## 🌟 Overview

DeployX is a comprehensive platform designed for modern developers to track their open-source contributions, verify repositories, and write code seamlessly in the cloud. It features an integrated cloud-based IDE, allowing users to write, execute, and push code directly to their GitHub repositories without ever leaving the browser.

Whether you're managing dozens of repositories, tracking your open-source journey, or simply need a quick sandbox to test out ideas and push them to GitHub, DeployX has you covered.

## ⚡ Features

### 🔐 Secure Authentication
- **GitHub OAuth Integration**: One-click login with GitHub to automatically sync your repositories and contribution stats.
- **OTP-based Verification**: Secure email-based OTP registration and login.

### 📊 Comprehensive Dashboard
- **Contribution Tracking**: Keep an eye on your commits, pull requests, and open issues.
- **Activity Logging**: Maintain a timeline of your pushes, repo verifications, and code executions.

### 💻 Built-in Online IDE
- **Multi-Language Support**: Write code in JavaScript, Python, TypeScript, Java, C++, Go, and more.
- **Live Code Execution**: Powered by the Paiza.io API, compile and run your code instantly.
- **Seamless GitHub Push**: Push your code edits directly to your GitHub repositories or specific branches with just one click.
- **Fetch from GitHub**: Pull existing files from your repos, edit them, and push updates securely.

### 🔍 Repository Management
- **Repository Verification**: Instantly analyze GitHub repositories. Get an AI-driven "Health Score" based on stars, forks, issues, licenses, and recent activity.
- **Tracked Repositories**: Bookmark and manage your most frequently visited or contributed-to repositories.

## 🛠️ Tech Stack

**Frontend:**
- ⚛️ React.js (Vite)
- 🎨 Tailwind CSS / Custom UI Framework
- 🔄 Axios for API consumption

**Backend:**
- 🐍 Python / Django
- 🌐 Django REST Framework
- 🔑 JWT & GitHub OAuth for Authentication
- 🗄️ SQLite (Development) / PostgreSQL (Production)

**External Services:**
- GitHub REST API (Repo data, Commits, OAuth, File management)
- Paiza.io API (Remote Code Execution)

## 🚀 Getting Started

### Prerequisites
- Node.js (v16+)
- Python 3.9+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Aditya-Kumar24/Deploy-X-.git
   cd Deploy-X-
   ```

2. **Backend Setup**
   ```bash
   cd deploy-x-django
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py runserver
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Environment Variables**
   Create a `.env` file in the `deploy-x-django` directory:
   ```env
   JWT_SECRET=your_jwt_secret_here
   GITHUB_CLIENT_ID=your_github_client_id
   GITHUB_CLIENT_SECRET=your_github_client_secret
   ```

### Running the Application (One-command)
If you have `concurrently` installed:
```bash
npm run dev
```

## 🤝 Contributing

Contributions are what make the open-source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.

## 📧 Contact

Project Link: [https://github.com/Aditya-Kumar24/Deploy-X-](https://github.com/Aditya-Kumar24/Deploy-X-)
