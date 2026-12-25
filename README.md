<p align="center">
  <a href="https://github.com/flohenri74-dev/sellbird-mistral">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/brand/sellbird-wordmark-white.svg">
      <img src="docs/brand/sellbird-wordmark.svg" alt="Sellbird Mistral Edition" width="300">
    </picture>
  </a>
</p>

<h1 align="center">Sellbird Mistral Edition</h1>

<p align="center">
  <strong>Your AI-powered sales workspace. Prospect smarter. Write personally. Stay in control.</strong>
</p>

<p align="center">
  An open-source sales prospecting and outreach platform powered by Mistral AI by default.
  Discover companies, identify decision-makers, research buying signals, prepare tailored outreach
  and manage replies — from a local dashboard you control.
</p>

<p align="center">
  <a href="https://github.com/flohenri74-dev/sellbird-mistral/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/flohenri74-dev/sellbird-mistral?style=flat&logo=github&label=stars&color=6d5dfc"></a>
  <a href="https://github.com/flohenri74-dev/sellbird-mistral/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/flohenri74-dev/sellbird-mistral/actions/workflows/tests.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: AGPL-3.0" src="https://img.shields.io/badge/license-AGPL--3.0-6d5dfc"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Default AI: Mistral" src="https://img.shields.io/badge/AI-Mistral%20default-ff7000">
</p>

<p align="center">
  <a href="https://console.mistral.ai/">Mistral AI Studio</a> ·
  <a href="https://github.com/flohenri74-dev/sellbird-mistral/issues">Report a bug</a> ·
  <a href="docs/">Documentation</a>
</p>

> **This repository is the Mistral-focused edition of Sellbird.** Mistral is the default AI provider (`mistral-large-latest`). The project also retains optional Claude and Codex provider integrations. See [AI provider, API access and costs](#ai-provider-api-access-and-costs) before getting started.

---

## ✨ At a glance

| Capability | What Sellbird helps you do |
|---|---|
| **Discover** | Find businesses that match your ideal customer profile. |
| **Research** | Read company websites and collect useful buying signals. |
| **Identify** | Find relevant owners, managers and decision-makers. |
| **Qualify** | Check email addresses and distinguish deliverable, risky, guessed and invalid results. |
| **Personalize** | Use the configured AI provider to prepare tailored email sequences and replies. |
| **Review** | Manage drafts, campaigns, leads and conversations in the dashboard. |
| **Stay in control** | Review outbound messages before sending; pause sending whenever needed. |

Sellbird can run the prospecting pipeline end to end, or you can stop after any stage and export the results.

## 🧠 Inside your AI workflow

Sellbird uses a provider layer called the **Brain**. In this edition, it is configured to use the Mistral API by default. The Brain powers tasks that benefit from language understanding, such as writing personalized outreach, analyzing context and preparing responses.

The rest of the workflow is deliberately handled by ordinary application code wherever possible: discovery, data storage, scheduling, usage tracking, validation and outbound safety checks do not need an LLM call for every step.

You can change the provider in `sellbird.yaml`:

```yaml
brain:
  provider: "mistral"
  model: "mistral-large-latest"
```

Supported provider values in this codebase are `mistral`, `claude` and `codex`. Mistral is the default for this edition.

## 🖥️ The app

Sellbird includes a local web dashboard with the main areas of the sales workflow:

- **Today** — a quick view of activity and items waiting for your attention.
- **Outbound** — drafts, campaigns, prospects and sending review.
- **Inbound** — leads and incoming conversations.
- **People** — contacts and company records.
- **Calendar** — scheduled activity and meetings.
- **Numbers** — usage, activity and pipeline metrics.
- **Set up** — provider, mailbox and integration configuration.

The dashboard is served locally by Sellbird. By default, it is available at `http://127.0.0.1:5555`; the CLI prints a private sign-in link when it starts.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/today-dark.png">
  <img alt="Sellbird dashboard Today view" src="docs/screenshots/today-light.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/outbound-dark.png">
  <img alt="Sellbird dashboard Outbound view with drafts awaiting review" src="docs/screenshots/outbound-light.png">
</picture>

<sub>Illustrations and demo records in screenshots are examples, not real prospect data.</sub>

## ⚙️ What it does

Sellbird is designed as a pipeline you can run end to end, or stop at any step.

| Stage | What happens | Guide |
|---|---|---|
| **Find companies** | Discover businesses matching your customer profile. The default OpenStreetMap source can be used without a paid prospecting account. | [Signals and pipeline](docs/signals-and-pipeline.md#1-discover--who-exists) |
| **Understand buying signals** | Inspect public company information and identify signals relevant to your offer. | [Signals](docs/signals-and-pipeline.md) |
| **Find decision-makers** | Look for relevant people and roles using available company information and configured sources. | [Prospecting pipeline](docs/signals-and-pipeline.md) |
| **Verify email addresses** | Check addresses and label their status. Guessed or invalid addresses are not treated as verified deliverable contacts. | [Deliverability](docs/deliverability.md) |
| **Write outreach** | Prepare personalized messages and follow-ups using the configured AI provider. | [Approval and sending](docs/approval-and-sending.md) |
| **Send messages** | Connect a supported mailbox and send within configured limits and safeguards. | [Mailbox setup](docs/configuration.md) |
| **Handle replies** | Organize incoming replies, prepare suggested answers and respect opt-outs. | [Dashboard](docs/dashboard.md) |

Want to review the data elsewhere? You can export prospecting results to CSV with `sellbird export`.

## 💳 AI provider, API access and costs

**Mistral is the default provider, but Sellbird calls the Mistral API.** A free Mistral Le Chat account does not automatically include free API usage.

To use the default configuration:

1. Create or sign in to your account at [Mistral AI Studio](https://console.mistral.ai/).
2. Open the [API keys page](https://console.mistral.ai/api-keys/).
3. Create an API key if API access and billing are available for your account.
4. Add the key to your local `.env` file as `MISTRAL_API_KEY`.

API availability, trial credits, pricing and usage limits are controlled by Mistral and may change. Check the current details in your Mistral console before running workloads. **Do not assume that a free Le Chat plan provides free API calls.**

Sellbird also retains optional `claude` and `codex` providers. Those use their respective local CLI/subscription integrations rather than the Mistral API. They have their own installation requirements and provider limits.

Other potential costs are separate from AI usage:

| Component | Cost notes |
|---|---|
| Mistral API | Billed according to your Mistral API account, model and usage; check current pricing in Mistral AI Studio. |
| OpenStreetMap discovery | The default discovery source is free to use, subject to the source's usage policies and availability. |
| Optional data providers | Some enrichment and discovery integrations are paid; review their pricing before enabling them. |
| Email mailbox | Your Gmail, Microsoft 365 or SMTP provider may charge for the mailbox. |
| Verification and warmup | Third-party services may have free tiers or paid plans. |

Sellbird records provider usage where supported. Use `sellbird usage` to inspect recorded usage. This is not a substitute for checking your provider's billing dashboard.

## 🚀 Quick start

### Requirements

- **Python 3.11 or newer**
- **A Mistral API key** for the default provider. Create one in [Mistral AI Studio](https://console.mistral.ai/api-keys/).
- **A mailbox** if you intend to send or receive email. You can install and explore the application before connecting one.
- **An email verification service** if you want to verify addresses. Without a verifier, addresses may remain guesses and are not eligible for sending under the default safeguards.

### 1. Get the project

```bash
git clone https://github.com/flohenri74-dev/sellbird-mistral.git
cd sellbird-mistral
```

### 2. Create a virtual environment and install

```bash
python3 -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -e .
```

### 3. Configure your environment

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and add your Mistral API key:

```dotenv
MISTRAL_API_KEY=your_mistral_api_key
```

Keep `.env` private. Never commit API keys, mailbox passwords, tokens or real prospect data to Git.

### 4. Run the setup wizard

```bash
sellbird setup
```

Follow the prompts to configure the AI provider, product profile and available integrations. Mistral is the default provider in this edition. The setup wizard checks the configured Mistral API key by making a test request.

### 5. Configure your product and ideal customer

Edit `sellbird.yaml` or use the setup flow. At minimum, describe:

- Your company and sender identity.
- The product or service you sell.
- Your ideal customer profile (industries, company size, roles and geography).
- Your offer and the action you want prospects to take.

Keep personal settings and secrets in local files such as `.env` and `sellbird.local.yaml`, not in tracked project files.

### 6. Open the dashboard

```bash
sellbird dashboard
```

Then follow the private local URL printed by the command. The dashboard normally listens on `127.0.0.1:5555`.

### 7. Start with a cautious discovery run

```bash
sellbird discover
```

Review the results before moving on to writing or sending. Explore the CLI help for other commands:

```bash
sellbird --help
```

On Linux, Docker is also supported: [Docker guide](docs/docker.md).

## 🔌 Connect your agent (optional)

Sellbird includes an MCP server so supported coding agents can access selected Sellbird information and actions.

```bash
sellbird connect
```

The command detects supported local agent configurations, shows the changes and asks for confirmation before writing them. The available integrations documented in this repository include Claude Code, Claude desktop and Codex.

Your connected agent can access an allowlisted set of Sellbird data and actions. It does **not** receive your dashboard token and cannot approve or send outbound email, resume sending, change secrets or bypass the application's approval controls.

See [Sellbird inside your agent app](docs/agent-app.md) and [MCP setup](docs/configuration.md).

## 🛡️ Nothing sends without your approval by default

Outbound email is held for review by default. You decide what gets approved and sent.

Sellbird includes safeguards such as:

- A review queue for outgoing messages.
- Configurable daily sending limits and quiet hours.
- Pre-send checks for message content and recipient status.
- Opt-out handling and do-not-contact rules.
- A pause command to stop sending.

Do not enable unattended sending until you understand the configuration, have tested with addresses you control and have checked the legal requirements that apply to your recipients and business.

Read [Approval and sending](docs/approval-and-sending.md) and [Legal and deliverability](docs/deliverability.md) before connecting a live mailbox.

## 🧪 Testing and development

Install the development dependencies:

```bash
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

The repository includes automated tests under `tests/`. Passing tests do not guarantee that every external integration, provider account, API key, mailbox or live sending workflow is configured correctly. Test external services separately and use controlled test accounts.

## 🗂️ Where your files live

Sellbird keeps configuration, knowledge and runtime data in its home folder. The location is selected in this order:

1. `SELLBIRD_HOME`, if set (the Docker image uses `/app`).
2. The project checkout folder when running from a checkout.
3. The platform's user data folder for an installed package.

| Platform | Default user data folder |
|---|---|
| macOS | `~/Library/Application Support/sellbird` |
| Windows | `%APPDATA%\sellbird` |
| Linux | `~/.local/share/sellbird` (or `$XDG_DATA_HOME/sellbird`) |

The home folder can contain configuration, prompts, skills, the SQLite database, logs and dashboard/agent tokens. Treat it as private application data.

## 📚 Documentation

| Guide | What's in it |
|---|---|
| [How Sellbird works](docs/how-it-works.md) | The heartbeat loop, provider architecture, project structure and design principles |
| [Signals and the prospecting pipeline](docs/signals-and-pipeline.md) | Discovery, profiling, enrichment, verification and buying signals |
| [Skills and sub-agents](docs/skills-and-agents.md) | Editable sales playbooks and agent responsibilities |
| [Approval and sending](docs/approval-and-sending.md) | The Outbox, approval controls, sending windows and signatures |
| [The dashboard and the data](docs/dashboard.md) | Dashboard screens, sign-in and data storage |
| [Configuration and commands](docs/configuration.md) | `.env`, `sellbird.yaml`, settings and CLI commands |
| [Extensions](docs/extensions.md) | Adding routes, heartbeat steps and commands |
| [Using Codex](docs/codex.md) | Configuring the optional Codex provider |
| [Sellbird inside your agent app](docs/agent-app.md) | Connecting an agent, chat cards and the dashboard side panel |
| [Inbound leads](docs/inbound-leads.md) · [Texting](docs/texting.md) · [Mentions](docs/mentions.md) · [Social](docs/social.md) · [Events](docs/events.md) | Lead capture, consent-first texts, brand mentions, social workflows and webhooks |
| [Legal and deliverability](docs/deliverability.md) | Sending rules, compliance and mailbox warmup |
| [Microsoft 365](docs/microsoft365.md) · [Precleared](docs/precleared.md) | Provider setup guides |
| [Docker](docs/docker.md) · [Troubleshooting](docs/troubleshooting.md) · [Roadmap](docs/roadmap.md) | Deployment, troubleshooting and planned work |

## 🧰 Recommended tools

Sellbird works without any paid account, but these are the services it recommends for each job:

- **Warm up your mailbox:** [TrulyInbox](https://trulyinbox.com/?via=sellbird)
- **Check addresses:** [Reoon](https://www.reoon.com/email-verifier/) (free tier), plus [ZeroBounce](https://www.zerobounce.net/members/signup) for catch-all domains
- **Find more businesses:** [DataForSEO](https://app.dataforseo.com/register)
- **Find the right person:** [Hunter](https://hunter.io/users/sign_up)

TrulyInbox links in this project are affiliate links: the maintainer may earn a commission, at no extra cost to you.

## 🤝 Contributing

Issues and pull requests are welcome.

Before contributing:

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Never commit API keys, credentials, private mailbox data or real prospect information.
3. Add or update tests when changing application behavior.
4. Sign off commits and complete the Contributor License Agreement if required by the contribution process.

For security vulnerabilities, follow [SECURITY.md](SECURITY.md) rather than opening a public issue.

## 📜 License and acknowledgements

This project is distributed under the **GNU Affero General Public License v3.0**. See [LICENSE](LICENSE) for the full terms.

Sellbird was previously named Harvey; historical compatibility and notices are retained in the codebase. This Mistral-focused edition builds on the existing Sellbird project structure and documentation. Please review [NOTICE](NOTICE) for third-party and historical license notices.

---

<p align="center">
  <strong>Sellbird Mistral Edition</strong><br>
  <sub>Find the right companies. Start better conversations. Keep the human in control.</sub>
</p>
