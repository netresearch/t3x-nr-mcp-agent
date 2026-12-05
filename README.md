<!-- SPDX-License-Identifier: GPL-2.0-or-later -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->
# AI Chat for TYPO3

[![CI](https://github.com/lufox-digital/t3x-nr-mcp-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/lufox-digital/t3x-nr-mcp-agent/actions)
<!-- [![Latest Stable Version](https://poser.pugx.org/netresearch/nr-mcp-agent/v)](https://packagist.org/packages/netresearch/nr-mcp-agent) -->

> [!NOTE]
> **Proof of concept.** This extension explores a concrete question: is agent-like behavior possible within the TYPO3 backend? It is not intended to answer whether this is the right architectural approach — the space is moving fast, and the tradeoffs between MCP, tool-calling, browser-side agents, and custom integrations are far from settled. The goal here is to show that it *works*, and to invite feedback from anyone thinking about the same problem. If you have thoughts, [open an issue](https://github.com/lufox-digital/t3x-nr-mcp-agent/issues).

AI Chat integrates a conversational AI assistant into the TYPO3 backend. It runs on
[nr-llm](https://github.com/lufox-digital/t3x-nr-llm)'s agent runtime and works through the
tools nr-llm registers: its builtin set, plus any
[Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server configured there.
Backend users manage content through natural language.

![AI agent creating a page, adding content, and rating it in TYPO3](Documentation/Images/AgentDemo.gif)

## Features

- **Integrated chat module** -- **AI > AI Chat** gives an overview of the chat
  (readiness, configuration, usage); the full-page chat, a Lit web component,
  opens from it.
- **Tools from nr-llm** -- The chat runs on nr-llm's agent runtime and tool
  registry: its builtin read and write tools, and any MCP server configured in
  nr-llm's *MCP Servers* module.
- **Conversation history** -- Persistent conversations with resume, rename,
  pin, and auto-archive support. Every list names a chat by its context —
  a guided tour by its skill and page — with the time of its last message
  and its status in words.
- **Background processing** -- Messages are processed via CLI commands (`exec` or
  `worker` mode), keeping the web server responsive.
- **Floating chat panel** -- A toolbar-triggered bottom panel that stays visible
  across module navigation, allowing users to chat while working in the page tree.
- **Markdown rendering** -- LLM responses are rendered as rich Markdown (headings,
  lists, code blocks, tables) using vendored [marked.js](https://marked.js.org/) v15
  and [DOMPurify](https://github.com/cure53/DOMPurify) v3. No build step required.
- **Missing alt texts** -- A list in the chat module of every image without an
  alt text the editor may fix, across pages and records, reached from the
  dashboard widgets "Check website" and "Recommended for your website".
  "Optimise" opens the chat beside the list on one image: the assistant
  proposes an alt text for that use, which the editor applies, varies, marks
  as decorative or skips, and moves on to the next hit.
- **Decorative images** -- A "Decorative image" checkbox on each use of an
  image; fluid_styled_content then outputs it with `alt=""` (with its static
  template right away, with site sets or an `@import` once the extension's
  set or setup is added; see the installation documentation), and the check
  for missing alt texts counts it as done. The assistant sets it with the
  tool `set_file_reference_decorative`, after an approval, once an
  administrator has enabled the tool.
- **Secure by design** -- Group-based access control, message length limits,
  concurrency caps, sanitized error messages, and XSS-safe Markdown rendering.

## Supported file formats

The AI chat supports file uploads for use as conversation attachments. Supported formats depend on your configured LLM provider:

| Format | MIME type | Availability |
|--------|-----------|-------------|
| PDF | `application/pdf` | Always (text extracted server-side) |
| DOCX | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | Always (text extracted server-side) |
| TXT | `text/plain` | Always |
| XLSX | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` | Requires `phpoffice/phpspreadsheet` (see below) |
| Images (JPEG, PNG, GIF, WebP; HEIC/HEIF on Gemini) | various | Requires a vision-capable provider; the exact set is whatever the provider advertises |
| Native PDF/DOCX | various | Requires a DocumentCapable provider (e.g. Anthropic Claude) |

When a provider natively supports a format (e.g. Claude natively handles PDFs), the file is sent as-is. Otherwise, text is extracted server-side and injected into the prompt.

### XLSX support (optional)

XLSX uploads require the optional `phpoffice/phpspreadsheet` library:

```bash
composer require phpoffice/phpspreadsheet:^3.0
```

If not installed, XLSX files will be rejected at upload time with a 422 response.

## Quick Start

1. Install the extension:

   ```bash
   composer require netresearch/nr-mcp-agent
   vendor/bin/typo3 database:updateschema
   ```

   This also installs EXT:filelist (`typo3/cms-filelist`); the file picker
   opens its element browser, so it must stay active.

2. In nr-llm, create a **Task** record that configures your LLM provider
   (e.g. OpenAI, Anthropic). Note the UID.

3. Go to **Admin Tools > Settings > Extension Configuration > nr_mcp_agent** and
   set `llmTaskUid` to the Task UID from step 2.

The chat opens from the chat icon in the top bar; the module **AI > AI Chat** shows whether it works, how it is configured and how it was used.

## DDEV Development

```bash
git clone https://github.com/lufox-digital/t3x-nr-mcp-agent.git
cd t3x-nr-mcp-agent
ddev start
ddev composer install
ddev typo3 database:updateschema
```

Run quality checks:

```bash
ddev composer ci             # All checks (PHPStan + CGL + tests)
ddev composer ci:phpstan     # Static analysis (includes architecture tests)
ddev composer ci:cgl         # Code style check
ddev composer ci:tests:unit  # Unit tests only
ddev composer ci:tests       # Unit + functional tests
ddev composer ci:mutation    # Mutation testing (Infection)
ddev composer fix:cgl        # Fix code style
```

Run JavaScript unit tests (Jest):

```bash
npm install
npm run test:js
```

For Docker-based testing that mirrors CI exactly (no DDEV required):

```bash
./Build/Scripts/runTests.sh -s unit        # Unit tests
./Build/Scripts/runTests.sh -s phpstan     # PHPStan
./Build/Scripts/runTests.sh -s cgl         # Code style check
./Build/Scripts/runTests.sh -s mutation    # Mutation testing
./Build/Scripts/runTests.sh -s unit -p 8.3 # Specific PHP version
```

## Configuration

All settings are in **Admin Tools > Settings > Extension Configuration > nr_mcp_agent**:

| Setting | Default | Description |
|---------|---------|-------------|
| `llmTaskUid` | `0` | UID of the nr-llm Task record **(required)** |
| `chatRunMaxIterations` | `0` | Model rounds an ordinary chat run may take; 0 uses nr-llm's default (`agent.defaultMaxIterations`), nr-llm caps it at `agent.maxIterations` |
| `processRunMaxIterations` | `12` | Model rounds a run of a guided process may take; nr-llm caps it at `agent.maxIterations` (20 unless changed) |
| `processingStrategy` | `exec` | `exec` (fork per request) or `worker` (long-running) |
| `allowedGroups` | *(empty)* | Comma-separated group UIDs (empty = all) |
| `maxMessageLength` | `10000` | Max characters per message |
| `maxActiveConversationsPerUser` | `3` | Max concurrent processing conversations |
| `autoArchiveDays` | `30` | Auto-archive after N days of inactivity |
| `attachmentFolder` | `ai-chat` | Folder for chat attachments in the default storage; a per-user subfolder is created inside it |
| `altTextExcludedTables` | *(empty)* | Tables the check for missing alt texts leaves out |
| `altTextExcludedFields` | `pages.og_image,pages.twitter_image,pages.nav_icon,be_users.avatar,backend_layout.icon` | Image fields (`table.field`) the check leaves out |

A site that names its own LLM configuration in the nr-llm site setting `nrllm.configuration` runs the chat on that configuration instead of the Task's. A site configuration whose model cannot call tools is refused with a message, never replaced (ADR-033).

For the full documentation, see the [Documentation/](Documentation/) folder or
the rendered docs on [docs.typo3.org](https://docs.typo3.org/).

Architectural decisions are documented as ADRs in [Documentation/Developer/ADR/](Documentation/Developer/ADR/).

## Acknowledgments

- **[nr-llm](https://github.com/lufox-digital/t3x-nr-llm)** -- The Lufox
  LLM abstraction layer for TYPO3.
- **[nr-vault](https://github.com/lufox-digital/t3x-nr-vault)** -- Secure
  credential storage for TYPO3.

## Security

What the extension protects and what it does not, its trust boundaries and the checks behind them: [docs/SECURITY-ASSURANCE.md](docs/SECURITY-ASSURANCE.md). Report vulnerabilities as described in the [Lufox security policy](https://github.com/lufox-digital/.github/blob/main/SECURITY.md), not in public issues.

## License

GPL-2.0-or-later. See [LICENSE](LICENSE) for details.
